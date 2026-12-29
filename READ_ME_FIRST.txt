HK IPO   |   30 December 2026   |   Excel AH live   |   HTML prices to 23 December

Open HK_IPO_Database_v1.xlsx in Excel or hk_ipo_dashboard.html in a browser.
The ZIP contains the same offline HTML. Extract it before opening.

IPO Live
The 23 December snapshot has 691 verified daily changes across 732 stocks.
The averages exclude 25 suspended securities, two stale quotes and 14 missing
quotes. A genuine unchanged close still counts. B4 opens in Stored mode.

Select Bloomberg in B4 for LAST_PRICE and PX_CLOSE_1D. Daily change is
last price divided by the previous close, less one. Sort using the table
header. For a numeric ranking, untick Unavailable in the 1D change filter.
B5 selects the classification. H34 selects a sector for the subsector chart.
Both summary panels cover the entire group, even when the table is filtered.

A/H
Excel connects to Bloomberg on opening. B4 selects an H or A code.
N28:N30 select comparison stocks. N60 accepts an H code for a new deal.
O60 and Q60 override the A code and H offer price.

F and G show today’s H and A returns against each previous close.
H subtracts G from F. An H gain of 6.74% and an A gain of 3.60% give
a spread of +3.14 percentage points on equal notionals, before costs and FX.
Both legs must have today's quote date. Missing previous closes leave
the daily trade blank or dashed without blocking a valid spot premium.

I shows the A premium, calculated as A × HKD per CNY ÷ H − 1.
J to L show premium changes in percentage points. The dates above them
are the previous common session and the last common session on or before
the 7-day and 1-month targets. Missing H, A or FX references leave a dash.
M is the offer premium where the original pricing inputs are available.
The selected share-class caps are in HKD millions and CNY millions.
Charts and comparisons require Bloomberg history and entitlements.

HTML A/H & AI chain
A/H history ends 23 December. HK AI chain screens 128 names across 14
stages. The default minimum is HK$20m traded on 28 December. Choose
All names to remove it. Chart opens a matched A/H pair. Compare A/H pairs
uses only the filtered dual listings. Sector changes retain manual selections.
The premium history requires matching H, A and FX dates. The HTML runs offline.

Database and pipeline
542 priced IPOs. The current A premium comes from the live AH sheet.
Database B2 controls Bloomberg valuations. All is the default. Selected
and Off are available to reduce terminal traffic. BBG Verify starts Off.
Rayson (6800) moved into Database on 18 December. The 24 December pipeline covers
six dated offers, six hearing-stage issuers and eight other records.
The timetable is dated 24 December. HKEX scheduled 3917 and 9875 for
29 December, after the cutoff. Their trading results are outside this file.
3671, 6155, 3257 and 6678 were scheduled for 30 December.
The recorded 5-, 21- and 63-session IPO returns now have matching
benchmark returns on all 1,593 completed windows.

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
