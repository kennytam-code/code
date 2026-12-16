"""Bounded standalone-data/source parity; never decode the whole data payload."""
import ast, base64, io, json, re, sys, zipfile, zlib
from hashlib import sha256
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'ipo_lib'))
import make_bundle
path, report=map(Path,sys.argv[1:])
vals={};syntax=[]
for line in path.open():
    found=False
    for key in ['_PAYLOAD','_MODULES','_LIBZIP']:
        if line.startswith(key+' = '):
            literal=line.split(' = ',1)[1].strip();found=True
            if key=='_MODULES':vals[key]=ast.literal_eval(literal)
            else:
                assert literal[0]==literal[-1]=='"' and re.fullmatch('[A-Za-z0-9+/=]*',literal[1:-1])
                vals[key]=literal[1:-1]
            syntax.append(key+' = None\n')
    if not found:syntax.append(line)
compile(''.join(syntax),'hk_ipo.py','exec');del syntax,literal,line
expected=list(dict.fromkeys(p for p in make_bundle.DATA_FILES if (ROOT/p).exists()))
actual=sha256();compressed=base64.b64decode(vals.pop('_PAYLOAD'));dec=zlib.decompressobj()
for start in range(0,len(compressed),8192):actual.update(dec.decompress(compressed[start:start+8192]))
actual.update(dec.flush());del compressed,dec
wanted=sha256();wanted.update(b'{')
for i,p in enumerate(expected):
    if i:wanted.update(b', ')
    wanted.update(json.dumps(p,ensure_ascii=False).encode());wanted.update(b': ')
    wanted.update(json.dumps((ROOT/p).read_text(),ensure_ascii=False).encode())
wanted.update(b'}');assert wanted.digest()==actual.digest()
with zipfile.ZipFile(io.BytesIO(base64.b64decode(vals['_LIBZIP']))) as z:
    for name in make_bundle.LIB_MODULES:
        value=z.read(name+'.py').decode();assert value==(ROOT/'ipo_lib'/f'{name}.py').read_text(),name
        compile(value,name+'.py','exec')
for name,value in vals['_MODULES'].items():assert value==make_bundle.module_blob(name),name
assert 'sort_safe_monitors' in make_bundle.LIB_MODULES
assert 'data/sort_safe_formulas.json' in expected
result=dict(data_files=len(expected),modules=len(make_bundle.LIB_MODULES),standalone_builders=len(vals['_MODULES']),compiles=True,parity=True)
report.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
