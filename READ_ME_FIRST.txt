HK IPO   |   29 December 2026   |   Prices through 23 December

Open HK_IPO_Database_v1.xlsx in Excel or hk_ipo_dashboard.html in a browser.
The ZIP contains the same offline HTML. Extract it before opening.

IPO Live
The 23 December close covers 716 of 732 securities with daily changes.
Two older quotes and 14 missing quotes are excluded from the averages.

Select Bloomberg in B4 for LAST_PRICE and PX_CLOSE_1D. Daily change is
last price divided by the previous close, less one. Sort using the table
header. For a numeric ranking, untick Unavailable in the 1D change filter.
The sector and subsector summaries use the same keyed data.
B5 switches the classification. Stored shows the dated snapshot.

A/H
Choose the chart stock in B4. Use an H code or a six-digit A code.
Keep leading zeros on mainland codes. 002600 CH and 2600 HK are different
companies. N28 to N30 accept the three comparison stocks.
E4 controls quotes and H4 controls chart history. Both open in Stored.
For live premiums with saved charts, set only E4 to Bloomberg.
The figures above the charts follow the stock selected in B4.
The right-hand checker accepts a bare H code at N60. O60 and Q60 override
the A code and H offer price if needed for a new deal. The checker leaves
unconfirmed IPO prices empty. The pipeline cap is indicative.

A premium = A price in CNY × HKD per CNY ÷ H price in HKD − 1.
J to L show premium changes in percentage points. A premium moving from 20% to
25% adds 5 pp. The 1D comparison uses the previous H trading session.
7D and 1M use the last eligible close on or before the calendar cutoff.
The saved 23 December comparisons use 22 December, 16 December and
23 November. Each date uses its own A close, H close and FX observation.
A and H class caps use Bloomberg and are shown in CNY m and HKD m.

Column M shows the daily return from buying H and shorting A with equal
notional on each side. It subtracts A’s return from H’s, each measured
against its own previous close. H +2% and A −2% give +4.00%. The figure
excludes FX, fees, financing and borrow. A dash means a price is missing.
E4 selects the saved close or Bloomberg LAST_PRICE and PX_CLOSE_1D.

Previously tracked pairs retain their earlier history. The 135 additional
pairs have chart data from December 2025 where traded. The first chart
date for those names is a coverage boundary. No IPO price is inferred.
The HTML A/H search accepts an A code, H code or company name.

Database and pipeline
542 priced IPOs. The current A premium follows the AH quote setting.
Database B2 controls Bloomberg valuations. All is the default. Selected
and Off are available to reduce terminal traffic. BBG Verify starts Off.
Rayson (6800) moved into Database on 18 December. The 24 December pipeline covers
six dated offers, six hearing-stage issuers and eight other records.
3917 and 9875 expect to list on 29 December. 3671, 6155, 3257 and 6678
expect to list on 30 December. Check filings for changes.

HTML Peer trades
Choose from 12 groups, then select a pair and a period. Company names
link to sources. Open the AI system guide for the steps from chips to apps.
Each share must have 20 traded sessions in the latest HKEX window. The initial minimum is HK$20m
per day. Choose HK$5m to include AXERA and SUNeVision.
XTX has no trading history at the snapshot date.
The charts start at the first shared close and exclude cash dividends.
The spread equals the first stock's return less the second's, in percentage
points. Excel retains its existing 35 pairs to limit live requests.

The HTML historical lock-up study retains its 2 October 2026 cutoff.

Bloomberg requires an entitled terminal and Excel add-in. Live replies,
permissions, latency and returned share-class cap units were not tested.

Rebuild the saved files with python hk_ipo.py build in a clean folder.
Use python hk_ipo.py update for a source refresh. Keep the update folder.
Review actual price dates, issuer changes, re-used codes and source warnings
before distributing. See START_HERE.md in the repository for release checks.
