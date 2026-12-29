# HK IPO database

**30 December 2026** · Closing prices through 23 December. See [START_HERE.md](START_HERE.md) and the [release manifest](data/release_state.json).

Use the files in `TO_NOMURA/`:

| File | Purpose |
|---|---|
| [Download Excel](https://github.com/kennytam-code/code/raw/refs/heads/main/HK_IPO_Database_v1.xlsx) | IPO Live, AH, Peer Trades, Screener, Database and Pipeline. |
| [Download HTML](https://github.com/kennytam-code/code/raw/refs/heads/main/hk_ipo_dashboard.html) | Self-contained offline charts and filters, including Lock-up. |
| `hk_ipo_dashboard.zip` | Compressed transfer copy; extract before opening. |
| `hk_ipo.py` | Standalone updater with embedded data and source modules. |
| `READ_ME_FIRST.txt` | Desk controls and update instructions. |

Database and Screener cover 542 IPOs. IPO Live has 691 verified daily returns across 732 securities. Choose Bloomberg in B4 for live monitoring. See the [monitor review](data/monitor_review_20261230.md) for exceptions and tests.
Excel AH streams Bloomberg quotes for 210 pairs. F and G show the daily H and A returns. H is long H minus A. I:L show the live premium and changes. Only M is fixed at IPO. N60 is the H-code checker.

The HTML HK AI chain screen covers 128 companies across 14 stages. It uses 28 December turnover with a default HK$20m filter. The premium charts are dated 23 December.

The HTML includes 12 peer groups and 161 confirmed historical lock-up events.
The pipeline was reviewed on 24 December. See [desk controls](TO_NOMURA/READ_ME_FIRST.txt) for coverage and the saved dates.

## Refresh and reproduce

```sh
python ipo.py status
python ipo.py refresh
python ipo.py build
python ipo.py check
```

The standalone updater uses `python hk_ipo.py update` for refresh/build and `build` for stored-data reproduction. Use a clean folder to reproduce the embedded data; existing persistent data is retained. Run one heavy operation at a time, Python capped at 512 MiB and Node at 384 MiB. Full workbooks use the staged native build; visual previews use small projections.

Methods, known issues, source evidence and release checks belong in the repository and audit CSV/JSON, not in extra workbook footnotes. The Notes sheet has been removed; its eleven named scoring inputs are preserved in the existing hidden calculation sheet. Read START_HERE before changing controls or build stages.

Screener B5 now offers H codes first and displays the resolved company beside it. HTML uses code-first search too. A/H shows separate price and premium panels. Multi-pair comparisons preserve manual selections across filters and use only observations with matching H, A and FX dates.
