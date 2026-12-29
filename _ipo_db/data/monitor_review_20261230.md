# IPO Live and A/H review

**30 December 2026 · Hong Kong**
The saved prices and HTML still end on 23 December 2026. The 28–29 December quotes were used for testing only. There is no new IPO or pipeline refresh in this review.

## IPO Live

B4 opens in Stored mode. Choose Bloomberg for the current Hong Kong session. B5 switches the classification column. H34 selects the sector for the subsector chart. Both summary panels use all valid returns in their group, even when the main table is filtered. Stock codes drive the price and return lookups when the table is sorted.

| 23 December snapshot | Stocks |
|---|---:|
| Monitor universe | 732 |
| Current and previous closes matched to HKEX | 691 |
| Trading suspended with a repeated price and current timestamp | 25 |
| Stale quotes | 2 |
| Missing quotes | 14 |

The 25 suspended stocks had been included as zero returns. They are now marked **Suspended** in the stored price column and excluded from returns, counts and sector bars. The 119 genuine unchanged closes remain in the sample. The archived source observations remain available in the updater. Subsequent snapshot refreshes check the date and prices in the HKEX bulletin before replacing a verified snapshot.

The checks matched the prior and current prices for each of the 691 rows against the [22 December](https://www.hkex.com.hk/eng/stat/smstat/dayquot/d261222e.htm) and [23 December](https://www.hkex.com.hk/eng/stat/smstat/dayquot/d261223e.htm) HKEX quotation sheets. All 25 excluded stocks were suspended on both days. Their codes were 1376, 1406, 1433, 1802, 2127, 2131, 2160, 2163, 2172, 2252, 2555, 2592, 2613, 2627, 2629, 2649, 2898, 6639, 6696, 6883, 6999, 9881, 9906, 9982 and 9986.

In Bloomberg mode a current quote needs a positive price and a current LAST_UPDATE_DT. The 1D return also needs a positive PX_CLOSE_1D and an earlier listing date. The live check relies on the date provided by Bloomberg. It cannot prove that a trade occurred if the vendor republishes a stale mark with today's date. IPO Live reuses 75 H-share quote dates from A/H. It requests the other 657 dates when Bloomberg is selected.

## A/H

The Excel A/H monitor is Bloomberg-only. Enter a short HK code or a six-digit A code in B4. Q7 and R7 show the selected H and A share-class market capitalisations in HKD millions and CNY millions, respectively. These are current class values. They are distinct from issuer-wide capitalisation at IPO. The offer check uses N60 for the H code, O60 for an optional A code and Q60 for an optional H offer price. An A code and offer price work before H trading starts.

| Field | Interpretation |
|---|---|
| F and G | Each leg’s LAST_PRICE divided by its own PX_CLOSE_1D, less one |
| H | Long H less short A, equal notionals, before costs, dividends or FX |
| I | A price in CNY × HKD per CNY ÷ H price in HKD, less one |
| J to L | Difference in the premium, in percentage points, from the displayed reference sessions |
| M | Fixed offer premium where the offer, earlier A close and FX reference are available |

The 1D premium uses the preceding common session. The 7D and 1M benchmarks use the last scheduled common session on or before the respective calendar target. All three prices must exist on that date. A missing observation no longer chooses an older one. If FX is stale, the spread can still calculate while the premium and its changes stay blank. The sheet displays the actual dates and counts of available spreads and premiums. The calendar retains Hong Kong half-days. It covers [HKEX 2026](https://www.hkex.com.hk/-/media/HKEX-Market/Services/Circulars-and-Notices/Participant-and-Members-Circulars/SEHK/2025/ce_SEHK_CT_075_2025.pdf), [HKEX 2027](https://www.hkex.com.hk/-/media/HKEX-Market/Services/Circulars-and-Notices/Participant-and-Members-Circulars/SEHK/2026/cc_SEHK_CT_077_2026.pdf), [SSE 2026](https://big5.sse.com.cn/site/cht/www.sse.com.cn/disclosure/announcement/general/c/c_20251222_10802507.shtml) and [SSE 2027](https://www.sse.com.cn/disclosure/announcement/general/c/c_20261223_10841920.shtml). Extend the calendar before 2028.

All 210 H-share closes matched HKEX for [23 November](https://www.hkex.com.hk/eng/stat/smstat/dayquot/d261123e.htm), [16 December](https://www.hkex.com.hk/eng/stat/smstat/dayquot/d261216e.htm), 22 December and 23 December. A-share and FX values were checked against dated source files. The 630 changes and 71 populated offer premiums were independently recalculated from the saved inputs. The other 139 offer premiums remain unpopulated. That arithmetic does not certify every underlying prospectus or provider value.

### Why a correct formula can still differ from a quote screen

The [28 December HKEX close](https://www.hkex.com.hk/eng/stat/smstat/dayquot/d261228e.htm) and [29 December HKEX reference price](https://www.hkex.com.hk/eng/stat/smstat/dayquot/d261229e.htm) differed for two H shares. The 29 December replay used actual 28 December closes. The workbook uses the requested Bloomberg PX_CLOSE_1D. Which reference the subscribed terminal returns on corporate-action dates remains unverified.

| H code | 28 Dec close | 29 Dec reference | 29 Dec close | vs close | vs reference |
|---|---:|---:|---:|---:|---:|
| 2476 | 93.150 | 91.982 | 92.400 | −0.81% | +0.45% |
| 3618 | 6.765 | 6.512 | 6.530 | −3.47% | +0.28% |

For 3308 and 300308, 446.40 ÷ 418.20 less 382.32 ÷ 369.02 gives **+3.1390 percentage points**. The H-share legs of the 210-pair replay matched both HKEX closing sheets. The A-share legs agreed with the corresponding archived mainland price series from [Tencent](https://web.ifzq.gtimg.cn/appstock/app/fqkline/get). This checks a dated example, independent of a live terminal feed.

## Chart and workbook checks

The HTML chart and comparison calculations keep 61,782 matched historical prices. They omit 3,435 points previously calculated from different dates. A gap can indicate a market holiday or missing observation. No interpolation or price smoothing was used. Search, broad sector, subsector and theme changes preserve manual selections. The chart contains only selected items within the active scope. Select all and select sector still explicitly replace the selection.

Five isolated recalculation cases covered dated quotes, stale and missing responses, stale FX, stored mode and a simulated resumption of trading for the 25 suspended names. The simulated prices were confined to test cases. They included all 732 monitor rows, 210 pairs, 38 IPO Live subsectors, 36 A/H summary groups, the manual offer check and four chart lines. Workbook checks also covered four sort orders, the two stored chart previews, XML relationships, duplicate/overlapping response ranges, error cells and dependency cycles. Automated checks exercised 17,640 dashboard chart render cases and 1,712 Excel selector cases. Numeric comparisons against the original visible sheets found changes only in the 25 affected IPO Live price/return rows and their summary cells.

**Limits.** No Bloomberg terminal or Excel add-in was connected for these tests. Native Microsoft Excel sorting, add-in refresh timing, field entitlements, displayed share-class cap units and memory use on the trading workstation remain unverified. The isolated tests used LibreOffice with dated or controlled replies in place of the vendor functions. The delivery workbook itself was built by the project's native pipeline and was never resaved through LibreOffice.
