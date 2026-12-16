HK IPO   |   16 December 2026

Open HK_IPO_Database_v1.xlsx in Excel or hk_ipo_dashboard.html in a browser.
The ZIP contains the same offline HTML. Extract it before opening.

IPO Live
The list covers 731 securities. The saved close is available for 715.
714 have a valid daily return. JPJ TCM (7682) debuted on 16 December.
Its offer price is not a previous trading close.

Select Bloomberg in B4 for LAST_PRICE and PX_CLOSE_1D. Daily change is
last price divided by the previous close, less one. Sort using the table
header. The sector and subsector summaries use the same keyed data.
B5 switches the classification. Stored shows the dated snapshot.

A/H
210 pairs are searchable by H or A code. Choose the chart stock in B4.
E4 controls quotes and H4 controls chart history. Both open in Stored.
For live premiums with saved charts, set only E4 to Bloomberg.
The right-hand checker accepts a bare H code at M60. O60 and Q60 override
the A code and H offer price if needed for a new deal.

A premium = A price in CNY × HKD per CNY ÷ H price in HKD − 1.
The change columns are percentage points. A premium moving from 20% to
25% adds 5 pp. The 1D comparison uses the previous H trading session.
7D and 1M use the last eligible close on or before the calendar cutoff.
The saved 16 December comparisons use 15 December, 9 December and
16 November. Each date uses its own A close, H close and FX observation.
A and H class caps use Bloomberg and are shown in CNY m and HKD m.

Previously tracked pairs retain their earlier history. The 135 additional
pairs have chart data from December 2025 where traded. The first chart
date for those names is a coverage boundary. No IPO price is inferred.
The HTML A/H search accepts an A code, H code or company name.

Database and pipeline
541 priced IPOs. The current A premium follows the AH quote setting.
Database B2 controls Bloomberg valuations. All is the default. Selected
and Off are available to reduce terminal traffic. BBG Verify starts Off.
The 21 pipeline entries include Rayson (6800), expected on 18 December,
12 hearing-stage issuers and eight watchlist or inactive records.
The calendar can change. See the linked HKEX announcements for terms.
The HTML historical lock-up study retains its 2 October 2026 cutoff.

Bloomberg requires an entitled terminal and Excel add-in. Live replies,
permissions, latency and returned share-class cap units were not tested.

Rebuild the saved files with python hk_ipo.py build in a clean folder.
Use python hk_ipo.py update for a source refresh. Keep the update folder.
Review actual price dates, issuer changes, re-used codes and source warnings
before distributing. See START_HERE.md in the repository for release checks.
