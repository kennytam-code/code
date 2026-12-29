# HK IPO desk files

**30 December 2026** · Excel A/H live via Bloomberg · HTML prices through **23 December 2026**

[Download Excel](https://github.com/kennytam-code/code/raw/refs/heads/main/HK_IPO_Database_v1.xlsx) · [Download HTML](https://github.com/kennytam-code/code/raw/refs/heads/main/hk_ipo_dashboard.html) · [Download ZIP](https://github.com/kennytam-code/code/raw/refs/heads/main/hk_ipo_dashboard.zip) · [Python updater](https://github.com/kennytam-code/code/raw/refs/heads/main/hk_ipo.py)

Open the downloaded HTML in a browser. If the shared drive blocks HTML, transfer the ZIP and extract it locally.

| View | Coverage |
|---|---|
| Database and Screener | 542 IPOs, including Rayson (6800) |
| Pipeline | Six dated offers and six hearing-stage issuers in the active view |
| IPO Live | 732 securities, 691 verified daily changes at the saved close |
| A/H | 210 live pairs with H 1D, A 1D and long H / short A in F:H |
| HTML AI chain | 128 stocks, 14 stages, HKEX turnover for 28 December |
| HTML Peer trades | 12 industry groups, company differences, turnover filters and paired return charts |

**IPO Live** opens on the 23 December snapshot. Choose Bloomberg in B4 to see the current session. The saved averages exclude 25 suspended names, two stale quotes and 14 missing quotes.

**Excel AH** uses Bloomberg for prices and history. H is the daily H return less the daily A return. In the 29 December replay, 3308 gained 6.74% and 300308 gained 3.60%, giving a spread of +3.14 percentage points before costs and FX. I is the FX-adjusted premium. J to L compare it with matched historical closes. M is the premium at the offer. Use N60 to check a new deal.

[See the monitor review](_ipo_db/data/monitor_review_20261230.md) for the source dates, two corporate-action reference differences and terminal checks still outstanding.

**HTML A/H & AI chain** includes a turnover screen and direct links to dual-listed charts. The HK$20m screen uses trading value on 28 December.

For Peer trades, the default turnover cutoff is HK$20m per day over 20 sessions. Both stocks must qualify. Prices in the dashboard are saved closes. Live quotes in Excel require the Bloomberg add-in and appropriate permissions.

[Desk instructions](READ_ME_FIRST.txt) · [Maintenance handover](_ipo_db/START_HERE.md) · [Release details](_ipo_db/data/release_state.json)
