# One-cell Jupyter script. Reads files in the Desktop folder "b" ONLY (never touches Outlook).
# Nomura: column A == Equity -> columns H, J, L
# SinoPac: column B == Account Equity -> columns D, F, H

from pathlib import Path
from io import BytesIO, StringIO
from datetime import date, datetime
import csv
import os
import re
import unicodedata

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# Optional: put the full folder path here, e.g. r'C:\Users\yourname\Desktop\b'
FOLDER_OVERRIDE = None
# If a SinoPac filename is one day later than the email subject, override the report date here.
# For example: {'1263583_11192026.csv': '2026-11-18'}
DATE_OVERRIDES = {}


def desktop_b_path():
    if FOLDER_OVERRIDE:
        return Path(FOLDER_OVERRIDE).expanduser()
    if os.environ.get('EQUITY_SOURCE_FOLDER'):
        return Path(os.environ['EQUITY_SOURCE_FOLDER']).expanduser()

    possibilities = []
    if os.name == 'nt':
        try:
            import winreg
            key_path = r'Software\Microsoft\Windows\CurrentVersion\Explorer\User Shell Folders'
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
                desktop = os.path.expandvars(winreg.QueryValueEx(key, 'Desktop')[0])
                possibilities.append(Path(desktop) / 'b')
        except Exception:
            pass
    possibilities.append(Path.home() / 'Desktop' / 'b')
    for envvar in ('OneDriveCommercial', 'OneDrive', 'OneDriveConsumer'):
        if os.environ.get(envvar):
            possibilities.append(Path(os.environ[envvar]) / 'Desktop' / 'b')
    possibilities.extend(Path.home().glob('OneDrive*/Desktop/b'))
    for p in possibilities:
        if p.is_dir():
            return p
    raise FileNotFoundError('Cannot find Desktop\\b. Set FOLDER_OVERRIDE to its complete path. Paths tried: ' +
                            ' ; '.join(str(p) for p in possibilities))


def normalize(value):
    if value is None:
        return ''
    return ' '.join(unicodedata.normalize('NFKC', str(value)).split()).casefold()


def value_at(row, column):
    return row[column - 1] if len(row) >= column else None


def tidy_value(value):
    if not isinstance(value, str):
        return value
    s = value.strip()
    if not s:
        return None
    number = s.replace(',', '').replace('$', '').replace(' ', '')
    negative = number.startswith('(') and number.endswith(')')
    if negative:
        number = number[1:-1]
    if re.fullmatch(r'[+-]?\d+(?:\.\d+)?', number):
        try:
            f = float(number) * (-1 if negative else 1)
            return int(f) if f.is_integer() else f
        except (ValueError, OverflowError):
            pass
    return s


def scan_rows(rows, sheet_name):
    found = {}
    for idx, row in enumerate(rows, 1):
        if not row:
            continue
        a, b = normalize(value_at(row, 1)), normalize(value_at(row, 2))
        if a == 'equity' and 'Nomura' not in found:
            found['Nomura'] = ([tidy_value(value_at(row, c)) for c in (8, 10, 12)], sheet_name, idx)
        if b == 'account equity' and 'SinoPac' not in found:
            found['SinoPac'] = ([tidy_value(value_at(row, c)) for c in (4, 6, 8)], sheet_name, idx)
        if len(found) == 2:
            break
    return found


def extract_workbook(path):
    matches = {}
    if path.suffix.lower() in ('.xlsx', '.xlsm'):
        # BytesIO plus finally/close prevents file locks from lingering in Jupyter.
        with open(path, 'rb') as fh:
            raw = fh.read()
        wb = load_workbook(BytesIO(raw), read_only=True, data_only=True)
        try:
            for ws in wb.worksheets:
                for kind, item in scan_rows(ws.iter_rows(values_only=True), ws.title).items():
                    matches.setdefault(kind, item)
                if len(matches) == 2:
                    break
        finally:
            wb.close()
    elif path.suffix.lower() == '.xls':
        try:
            import xlrd
        except ImportError:
            raise RuntimeError('Old .xls format detected. Run %pip install xlrd, then rerun.')
        book = xlrd.open_workbook(str(path), on_demand=True)
        try:
            for sh in book.sheets():
                rows = (sh.row_values(i) for i in range(sh.nrows))
                for kind, item in scan_rows(rows, sh.name).items():
                    matches.setdefault(kind, item)
                if len(matches) == 2:
                    break
        finally:
            book.release_resources()
    return matches


def extract_csv(path):
    raw = path.read_bytes()
    encodings = (('utf-16',) if raw.startswith((b'\xff\xfe', b'\xfe\xff'))
                 else ('utf-8-sig', 'cp950', 'gb18030', 'cp1252', 'latin-1'))
    last_error = None
    for encoding in encodings:
        try:
            content = raw.decode(encoding)
            if '\x00' in content:
                continue
            return scan_rows(csv.reader(StringIO(content)), 'CSV')
        except (UnicodeError, csv.Error) as exc:
            last_error = exc
    raise ValueError('Unable to decode CSV: {}'.format(last_error))


def report_date_from_filename(path, kind):
    override = DATE_OVERRIDES.get(path.name, DATE_OVERRIDES.get(path.name.lower()))
    if override:
        return datetime.strptime(override, '%Y-%m-%d').date()
    stem = path.stem
    patterns = ([ (r'(?<!\d)(20\d{6})(?!\d)', '%Y%m%d'),
                  (r'(?<!\d)(20\d\d-\d\d-\d\d)(?!\d)', '%Y-%m-%d')]
                if kind == 'Nomura' else
                [ (r'(?<!\d)(\d{8})(?!\d)', '%m%d%Y'),
                  (r'(?<!\d)(20\d\d-\d\d-\d\d)(?!\d)', '%Y-%m-%d')])
    for regex, fmt in patterns:
        for match in re.finditer(regex, stem):
            try:
                return datetime.strptime(match.group(1), fmt).date()
            except ValueError:
                continue
    return None


def write_output(folder, results, audit):
    wb = Workbook()
    summary = wb.active
    summary.title = 'Daily Summary'
    summary.append(['Report Date', 'Nomura H', 'Nomura J', 'Nomura L',
                    'SinoPac D', 'SinoPac F', 'SinoPac H',
                    'Nomura File', 'SinoPac File'])
    all_dates = sorted({day for day, kind in results})
    for day in all_dates:
        nom = results.get((day, 'Nomura'))
        sino = results.get((day, 'SinoPac'))
        summary.append([day] + (nom['values'] if nom else [None]*3)
                       + (sino['values'] if sino else [None]*3)
                       + [nom['filename'] if nom else '', sino['filename'] if sino else ''])
    for row in summary.iter_rows(min_row=2, min_col=1, max_col=1):
        row[0].number_format = 'yyyy-mm-dd'
    summary.freeze_panes = 'B2'
    summary.auto_filter.ref = summary.dimensions

    log_sheet = wb.create_sheet('File Audit')
    log_sheet.append(['Filename', 'Type', 'Report Date', 'Worksheet', 'Row',
                      'H / D', 'J / F', 'L / H', 'Status / Error'])
    for line in audit:
        log_sheet.append(line)
    log_sheet.freeze_panes = 'A2'
    log_sheet.auto_filter.ref = log_sheet.dimensions

    for sh in (summary, log_sheet):
        sh.sheet_view.showGridLines = False
        sh.row_dimensions[1].height = 29
        for cell in sh[1]:
            cell.fill = PatternFill('solid', fgColor='17365D')
            cell.font = Font(name='Calibri', size=11, bold=True, color='FFFFFF')
            cell.alignment = Alignment(vertical='center', wrap_text=True)
        for i in range(2, sh.max_row + 1):
            if i % 2 == 0:
                for cell in sh[i]:
                    cell.fill = PatternFill('solid', fgColor='F3F7FC')
        widths = ([16, 17, 17, 17, 17, 17, 17, 38, 38] if sh == summary
                  else [38, 14, 16, 20, 8, 16, 16, 16, 70])
        for col, width in enumerate(widths, 1):
            sh.column_dimensions[get_column_letter(col)].width = width
    output = folder.parent / ('Equity_Extracted_From_b_' + datetime.now().strftime('%Y%m%d_%H%M%S') + '.xlsx')
    wb.save(str(output))
    wb.close()
    return output, len(all_dates)


def run():
    folder = desktop_b_path()
    print('[FOLDER]', folder)
    supported = {'.xlsx', '.xlsm', '.xls', '.csv'}
    files = sorted((p for p in folder.rglob('*') if p.is_file()
                    and p.suffix.lower() in supported and not p.name.startswith('~$')),
                   key=lambda p: p.name.lower())
    print('[FILES FOUND]', len(files))
    if not files:
        print('No Excel/CSV files in folder b. Put the attachments there, then rerun.')
        return None

    results = {}
    audit = []
    for idx, path in enumerate(files, 1):
        try:
            extracted = (extract_csv(path) if path.suffix.lower() == '.csv'
                         else extract_workbook(path))
            if not extracted:
                audit.append([path.name, '', '', '', '', '', '', '',
                              'NO MATCH: A=Equity or B=Account Equity not found'])
                print('[{}/{}] [NO MATCH] {}'.format(idx, len(files), path.name))
                continue
            for kind, (values, sheet_name, row_num) in extracted.items():
                dt = report_date_from_filename(path, kind)
                if dt is None:
                    msg = 'DATE NOT FOUND in filename; add to DATE_OVERRIDES'
                elif all(v is None for v in values):
                    msg = 'EMPTY VALUES: check file / formula cached results'
                else:
                    msg = 'OK'
                if dt is not None:
                    key = (dt, kind)
                    score = sum(v is not None for v in values)
                    candidate = dict(values=values, filename=path.name, score=score,
                                     mtime=path.stat().st_mtime)
                    old = results.get(key)
                    if old is None or (score, candidate['mtime']) > (old['score'], old['mtime']):
                        results[key] = candidate
                        if old:
                            msg += ' (replaces duplicate: {})'.format(old['filename'])
                    else:
                        msg += ' (duplicate, kept {})'.format(old['filename'])
                audit.append([path.name, kind, dt.isoformat() if dt else '', sheet_name,
                              row_num] + values + [msg])
                print('[{}/{}] [{}] {} | {} | {} | {}'.format(
                    idx, len(files), kind, dt.isoformat() if dt else 'DATE MISSING',
                    path.name, values, msg))
        except Exception as exc:
            audit.append([path.name, '', '', '', '', '', '', '',
                          'ERROR: {}: {}'.format(type(exc).__name__, exc)])
            print('[{}/{}] [ERROR] {}: {}: {}'.format(idx, len(files), path.name,
                                                    type(exc).__name__, exc))

    output, n_dates = write_output(folder, results, audit)
    n_nom = sum(kind == 'Nomura' for _, kind in results)
    n_sin = sum(kind == 'SinoPac' for _, kind in results)
    print('\n[COMPLETE] Nomura: {} dates | SinoPac: {} dates | Total dates: {}'.format(
          n_nom, n_sin, n_dates))
    print('[OUTPUT]', output)
    print('Check the File Audit sheet for any NO MATCH / DATE NOT FOUND / ERROR.')
    return output

output_file = run()
