# HK IPO desk files

**29 December 2026** · Closing prices through **23 December 2026**

[Download Excel](https://github.com/kennytam-code/code/raw/refs/heads/main/HK_IPO_Database_v1.xlsx) · [Download HTML](https://github.com/kennytam-code/code/raw/refs/heads/main/hk_ipo_dashboard.html) · [Download ZIP](https://github.com/kennytam-code/code/raw/refs/heads/main/hk_ipo_dashboard.zip) · [Python updater](https://github.com/kennytam-code/code/raw/refs/heads/main/hk_ipo.py)

Open the downloaded HTML in a browser. If the shared drive blocks HTML, transfer the ZIP and extract it locally.

| View | Coverage |
|---|---|
| Database and Screener | 542 IPOs, including Rayson (6800) |
| Pipeline | Six dated offers and six hearing-stage issuers in the active view |
| IPO Live | 732 securities, 716 current daily changes |
| A/H | 210 pairs with premium changes and the daily long H / short A return in column M |
| HTML Peer trades | 12 industry groups, company differences, turnover filters and paired return charts |

**AH column M** subtracts the A-share return from the H-share return using each previous close. H +2% and A −2% give +4.00% before FX and costs. Set E4 to Bloomberg for live prices. The H-code checker is in N60.

The default turnover cutoff is HK$20m per day over 20 sessions. Both stocks must qualify. Prices in the dashboard are saved closes. Live quotes in Excel require the Bloomberg add-in and appropriate permissions.

[Desk instructions](READ_ME_FIRST.txt) · [Maintenance handover](_ipo_db/START_HERE.md) · [Release details](_ipo_db/data/release_state.json)

**IPO / lock-up email notebook — 19 November 2026**

[Open the two-cell notebook](HK_IPO_Two_Emails.ipynb) · [Download notebook](https://github.com/kennytam-code/code/raw/refs/heads/main/HK_IPO_Two_Emails.ipynb) · [Copy cell 2 only](HK_IPO_Second_Email_Cell.py) · [Instructions and checks](_ipo_db/ipo_email/README.md)

Run cell 1, then cell 2 in your Bloomberg-enabled Jupyter environment. The original first cell is unchanged. Cell 2 creates a separate unsent Outlook draft for YES/NEW shortable lock-ups, with IPO/latest prices, price changes, unlock metrics, average 20-day turnover in **USD millions** and an A-share flag.

The revised email uses **Times New Roman**, highlights unlock percentages **strictly above 30%** in amber and **A-share YES** in green, and preserves the stock hyperlinks from cell 1. The shortable column is removed. The body starts directly with the eleven-column table, without a title block or footnotes. USD turnover uses one shared Bloomberg USD/HKD quote; FX failures leave USD turnover unavailable while the draft still saves.

[View the email preview — fictional data](_ipo_db/ipo_email/sample_email.png)

All **49 offline tests passed**, and the preview was checked at 1440 px and 1100 px. The unchanged A-share lookup resolved all 69 stocks in its dated 17 November public-web coverage check. Live Bloomberg, the corporate proxy and Windows Outlook remain unverified here.
