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

**IPO / lock-up email notebook — 19 November 2026**

[Open the two-cell notebook](HK_IPO_Two_Emails.ipynb) · [Download notebook](https://github.com/kennytam-code/code/raw/refs/heads/main/HK_IPO_Two_Emails.ipynb) · [Copy cell 2 only](HK_IPO_Second_Email_Cell.py) · [Instructions and checks](_ipo_db/ipo_email/README.md)

Run cell 1, then cell 2 in your Bloomberg-enabled Jupyter environment. The original first cell is unchanged. Cell 2 creates a separate unsent Outlook draft for YES/NEW shortable lock-ups, with IPO/latest prices, price changes, unlock metrics, average 20-day turnover in **USD millions** and an A-share flag.

The revised email uses **Times New Roman**, highlights unlock percentages **strictly above 30%** in amber and **A-share YES** in green, and preserves the stock hyperlinks from cell 1. The shortable column is removed. The body starts directly with the eleven-column table, without a title block or footnotes. USD turnover uses one shared Bloomberg USD/HKD quote; FX failures leave USD turnover unavailable while the draft still saves.

[View the email preview — fictional data](_ipo_db/ipo_email/sample_email.png)

All **49 offline tests passed**, and the preview was checked at 1440 px and 1100 px. The unchanged A-share lookup resolved all 69 stocks in its dated 17 November public-web coverage check. Live Bloomberg, the corporate proxy and Windows Outlook remain unverified here.
