# HK IPO — current handover

Read this file, then `data/release_state.json`. The latest instruction wins over
older dated entries in `MAINTENANCE.md`. This file is intended for the next AI or
analyst, including a session with no conversation history.

## 30 December 2026 · IPO Live and A/H release

Use [the monitor review](data/monitor_review_20261230.md) and the release manifest.
This is a monitor correction. The saved close remains 23 December. The 29 December
replay is test evidence only. Do not copy its prices into the desk.

IPO Live B4 opens in Stored. Keep the 25 suspended observations in the dated
HKEX review, away from the 691 current quote rows. There are two older quotes
and 14 absent names. A trading resumption must flow through in Bloomberg mode.
Recheck the publication date and header of the HKEX daily bulletin before
replacing the stored snapshot. Retain genuine traded flat closes.

Use the common-session calendar in ah_basis.py for the three premium windows.
It covers 2026 and 2027. Refresh with both exchanges before 2028. Never reuse
a different date for a missing H, A or FX observation. Each daily spread leg
uses the individual quoted previous close. Check the two 29 December ex-date
reference differences in the review. Keep the share-class cap requests limited
to the selected pair. Check both calendars, stale FX, the IPO offer checker
and the sorted group summaries with [the replay cases](tools/monitor_replay/README.md).
The live Bloomberg add-in remains untested. Do not infer performance from the
isolated cases. Run all checks listed below before releasing. Keep iteration off.

## 29 December 2026 · Final calculation and layout checks

This follow-up keeps the 23 December market snapshot, 24 December pipeline
and 28 December AI turnover screen. HKEX scheduled 9875 and 3917 on
29 December. Check their final allotment notices and trading records first
when advancing the snapshot. A calendar date alone is insufficient.

The live A/H premium requires today's two share prices and positive CNYHKD.
Both previous closes are needed for the long H / short A trade only. The
manual offer check needs today's A quote and a valid H offer. The stored
offer premium remains the only fixed premium on the Excel desk. The HTML
price and premium panels share a date range and stack on small screens.

Run tools/test_ah_live_windows.py after the staged build, alongside the
checks below. It tests 630 changes using saved data in place of BDH output.
Run ipo_lib/audit_prices.py and ipo_lib/audit_numbers.py. Since-IPO price
returns use share-count changes in the holding period. For the latest
filings use exact allocation counts to verify float and check the resulting
rounded percentage. Do not infer allocations from rounded percentages.

The offline 3033.HK series now includes the nine omitted October sessions.
Recheck all completed benchmark windows, the two endpoint bins in Market,
and the HTML / Excel data against the canonical records before releasing.
Details and sources are in data/desk_final_review_20261229.json.

## 29 December 2026 · Bloomberg-only A/H monitor

The latest correction supersedes the source switches and column M return.
Use the main root or TO_NOMURA release. E4 and H4 are fixed Bloomberg
indicators. Never repopulate the current quote cells or chart caches with
historical values. Column F is H 1D, G is A 1D and H is F minus G. Each leg
uses LAST_PRICE, PX_CLOSE_1D and its own LAST_UPDATE_DT against TODAY().
A missing or stale leg leaves the trade unpriced. No FX or costs in the
trade. I is the live A premium, J:L are its changes in percentage points.
Only M retains a fixed premium at offer. Preserve N60, the selected-pair
share-class caps in Q7:R7, Database BT links and both chart sources.

The last staged pass is ipo_lib/ah_pair_day.py after desk_performance.py.
Run tools/test_ah_pair_day_20261229.py and tools/test_release_20261229.py
plus the presentation, sort, desk, chart, dependency and browser checks below.
data/ah_live_test_quotes.json is a dated offline replay only. It must never
populate the workbook. The terminal is needed for live testing. See
data/desk_live_review_20261229.json for the release scope.

HTML premium history remains dated 23 December. The AI chain in
data/ai_chain.json uses single-session HKEX turnover, dated independently.
Review listing identities and product exposure at refresh. Update membership
manually. peer_groups.refresh_ai_turnover updates trading values from a new
HKEX sheet. The 20-session peer trade filter remains separate.

Restore missing ignored batches from the prior verified standalone updater
before rebuilding a fresh checkout. Verify the release hashes in both paths.

## 27 December 2026 · Prior desk review

Prices still end on 23 December and the dated pipeline review remains 24 December.
See data/desk_review_20261227.json for tests, price sources and known limits.

Run ipo_lib/desk_performance.py after ah_desk_review.
Preserve ticker lookup after sorting,
the shared first comparison series and the dated Peer Chart window. Leave
Database B2 on All by default and BBG Verify B2 Off. No terminal was connected.
If a user sees a circular warning again, record Excel's first indicated cell,
the source selectors and any open add-ins before changing the file. Keep
iteration off for diagnostic copies and never enable it to hide a cycle.

The HTML peer view now covers 12 groups with 32 profiles, including 6678
awaiting listing. Do not expand Excel requests for these HTML groups. Maintain
data/peer_desk.json and data/peer_desk_sources.json together. Keep source
links, compare both legs on matching trading dates and omit snapshot quotes
and one-day columns. Use 20 HKEX sessions and a default HK$20m filter.

In addition to the 24 December workbook checks, run tools/test_desk_20261227.py,
tools/test_dependencies_20261227.py out/HK_IPO_Database_v1.xlsx,
tools/test_ah_detail_20261227.mjs and tools/desk_browser_20261227.mjs.
Use the latter two instead of their 24 December counterparts. Stage the
native build and run one heavy operation at a time. Check the bundle in a
clean folder and verify the release hashes before any authorized publication.

## 24 December 2026 · Historical release

Latest completed close 23 December. Database and Screener have 542 priced
IPOs. Rayson (6800) listed 18 December. The six dated offers are 3917, 9875,
3671, 6155, 3257 and 6678. Treat their timetables as indicative until listing.
Check data/desk_review_20261224.json and data/release_state.json before refreshing.
Use 716 same-date last/previous quote pairs across 732 monitored securities.
Keep stale prices out of both cached values and the hidden BS/BT inputs.
Preserve both capitalisation events for 6656 in data/manual_splits.json.
A/H retains 210 pairs with 22 Dec, 16 Dec and 23 Nov comparison dates.

HTML Peer trades uses data/peer_desk.json and ipo_lib/peer_groups.py.
Keep the seven groups separate from the Excel roster to limit live requests.
Maintain profiles and cited sources together. Qualify both legs against the
last 20 HKEX sessions, then compute price returns on common trading dates.
HK$20m average daily turnover is the default. Do not give a prospective IPO a
price. After first trade validate ticker identity and allow 20 traded observations
before inclusion. The monitor refresh updates the group histories and turnover.
Refresh the Hang Seng calendar first. A quote conflict should stop the release.
A fresh checkout may lack ignored historical raw batches. Recover only missing
inputs from the last verified standalone package in a separate working directory.
Never overwrite edited project data with stale package contents.

Run the existing staged build and checks below with 20261224 fixtures,
including tools/desk_browser_20261224.mjs and tools/test_ah_desk_review.py.
Keep the Python 512 MiB and Node 384 MiB limits. Run one stage at a time.
Publish the verified desk files at the repository root and in _ipo_db/TO_NOMURA
only with authorization for that release. Preserve the existing notebook,
studies and other unrelated files.

## 16 December 2026

Historical release. The latest dated section above supersedes these counts.
The Database contains 541 priced listings. The Live scope is separate at
731 securities. CTG's 1821 introduction replaced ESR on the supplemental
roster. Never convert a listing by introduction into a priced IPO.

A/H now contains 210 matched pairs. Keep the 75 original windows and the
135 market-only histories in data/ah_extended.json separate until the last
native pass. ipo_lib/full_market_workbook.py extends the keyed table, group
averages, chart selectors, recent quote requests, history and CSI ranges.
The source of truth for added names is the current HKEX equity list matched
to the AAStocks A+H list. Reconcile both legs before accepting roster changes.
The extended histories start in December 2025. Do not treat the left edge
as an H IPO date, an IPO price or a genuine pre-listing benchmark window.
An actual H offering reference is required before displaying IPO premium.

The current premium is A × HKD per CNY ÷ H − 1. Only the change in the
premium is scaled by 100, once, to percentage points. Rebuild the three
baselines independently with the FX observed on each date. The current
AAStocks discount field uses the inverse convention. Do not plot it.
Use only an exact H quote date to reuse the stored references in live mode.
Keep E4 independent of H4. Market Data owns fixed ticker rows. Refresh the
Database current field and the offline Screener with the same dated premium.
Avoid stale days in the Live average and exclude first-day offer references.

Do not expand Peer Data into a rectangular range. Its sparse H:N metadata
and the last reachable row of every price lookup must match the actual
history lengths. Keep the staged native build within 512 MiB per Python
process. Use a 384 MiB Node heap. Run one heavy operation at a time.

Review data/desk_review_20261216.json for the source and date boundaries.
Preserve dated manual reviews on a refresh. The A/H history refresh updates
existing core and extended pairs. A changed identity, conflict, missing feed
or new corporate action requires review. Never publish the intermediate
workbook left by a failed stage. Use the delivery hashes in release_state.

Run the staged builder, HTML builder and make_bundle sequentially. The
release checks are tools/test_native_desk.py, tools/test_presentation_package.py,
tools/test_release_20261216.py, tools/test_market_sort_20261216.py (workbook
and JSON output), tools/test_ah_detail_20261216.mjs, the browser smoke test
and tools/test_bundle_parity.py (standalone script and JSON output).
Adjust dated fixture counts and cutoff dates for a new release. Current
checks do not establish the behaviour of the Bloomberg add-in on a terminal.
Publish checked files to both the GitHub root and _ipo_db/TO_NOMURA only
with the user's authorization for that release. Preserve all other studies.

### A/H follow-up review

The latest local workbook and dashboard refine the 16 December snapshot.
The previous GitHub release is 3d5b094. Check the manifest for the scope
of later publications. Run tools/test_ah_desk_review.py after each rebuild.
The last native stage is ipo_lib/ah_desk_review.py. It runs after the
market-wide extension. Do not redistribute an earlier intermediate file.

B4 and N28:N30 accept H codes or full six-digit A codes. Keep their text
format. 002600, 002202 and 000338 would map to unrelated H codes if their
leading zeros were lost. Check 2315, 9969 and 9995 for late A admission.
Both CSI 300 and A returns start at the first common observation in the
selected window. A new price mark requires a dated quote for that session.
Never treat Pipeline column I, the top of a price range, as a final IPO
price in the M60 calculator. For a new deal the analyst can enter Q60.

## 26 November: Live daily changes and sorting

Read data/live_sort_review_20261126/REVIEW.md and validation.json. IPO Live
and AH now match stable stock codes when sorted. Live prices and previous
closes are owned by Market Data, using scalar LAST_PRICE and PX_CLOSE_1D.
BW calculates current price / previous close - 1. Sector and subsector means
use that same immutable roster. Never pair a sorted return column with
unsorted classification rows. Missing/nonpositive prices stay Unavailable.

AH C contains the stable H-code key; all other roster fields, cap ticker
arguments, IPO/current premium and 1D/7D/1M references match that code.
223 numeric change caches and 150 quote caches now have numeric types.
Current premium remains A(CNY) * HKD per CNY / H(HKD) - 1; changes remain pp.
Database continues its bounded code lookup. The independent live checker,
history calls and charts are unchanged. No Bloomberg requests were added.

Final native stage: sort_safe_monitors.apply, after remove_cell_notes.
Config data/sort_safe_formulas.json is Artifact-authored and included with
the new module in the standalone updater. Run tools/test_sort_safe_monitors.py
with explicit before/after/report paths; also run native/package checks.
Do not assert live Bloomberg testing from mocked formula fixtures.
This is a formula repair, not a data refresh: Live snapshot is 9 November;
AH/FX 13 November. Other financial data and Word studies remain unchanged.
This release is local; GitHub retains the prior 15 November publication.

## 15 November: A/H refresh, two HTML chart panels and cap review

Read data/ah_review_20261115/REVIEW.md and validation.json first. All 75 existing
A/H pairs and CSI/FX now end on 13 November. 4,152 raw closes appended; all 150
latest A/H prices match a second provider. This does not refresh Database
historical returns, pipeline, peer or IPO Live prices; their dates are retained.

HTML detail now shows A/H prices above premium on aligned date axes, with an
optional indexed CSI 300 comparison. Retain actual latest observation dates
in the embed: the H-share corporate-action factors require them. Preserve gaps,
separate comparison modes, active scope and six-line pagination. Peer snapshot
date must come from peer_pairs, not the A/H snapshot.

Excel F:G headers now explicitly say A-class cap / CNY m and H-class cap /
HKD m. All 150 scalar CURRENT_MARKET_CAP_SHARE_CLASS formulas remain unchanged.
Two HKEX class-share examples are documented in market_cap_sources.json. They
are month-end reference arithmetic, not live caps. The reported Bloomberg
error could not be reproduced without the user's values/terminal. Actual field
units, coverage and entitlements remain unverified; do not claim otherwise.
No extra Bloomberg calls. Stored defaults and the Database code-based link remain.

Both update entry points include refresh_ah_history after ah-study and before
monitor-data. The new sequential refresh is independent of the IPO-return date;
build remains offline. Overlap conflicts fail, weekend dates stay actual and
gaps over a year require a dated backfill. prepare_ah_reference now writes
ah_chart_review_latest.json without replacing the old dated chart audit.

Native Excel opened without repair; refreshed AH table/charts inspected.
Browser controls, 6,300 detail renders, 450 Screener chart renders, arithmetic,
package/formula checks and bounded Artifact projection passed. No live terminal
test. Final files are in TO_NOMURA/export. User authorised publication on
15 November; see release_state.json for actual publication/verification status.
The release includes the new refresh module, all changed A/H caches/reference
batches, cap-label config and checked downloads at repository root and TO_NOMURA.

## 10 November: source review, A/H IPO references and Database presentation

Read data/demand_review_20261109/REVIEW.md and validation.json for this release.
32 IPO caps corrected/filled from 34 reviewed capital records; dependent IPO
valuations follow the accepted capital. All 524 populated institutional multiples
reconcile to retained filing evidence; three legitimate non-numeric cases remain.
Clawback now has 526 supported outcomes and one held blank (2550). 2636 changed
No to filed N/A. 145 Mechanism B rows explicitly show B / N/A; two A and 20 18C.
Do not infer mechanisms/outcomes from final percentages or dates. Internal
Unconfirmed status is audit metadata only; never put it back into desk cells.

168 final public-allocation counts and four missing listing tapes/fields were
recovered; all 527 Day-1 volume / retail-allocation ratios have inputs. Exclude
separately reserved employees where the source separates them; respect HDR units.
Five A/H IPO premiums corrected for dated FX inputs: 3308,3223,9976,9607,2636.
All 75 roster cap formulas checked for ticker/field/units wiring. Keep scalar
CURRENT_MARKET_CAP_SHARE_CLASS, not issuer-wide CUR_MKT_CAP. Terminal response
units/entitlements remain untested. Four IPO premiums are legitimately absent:
three A-after-H listings plus 6690 without an H offer price.

Accepted batches: allocation_source_review, capital_source_review,
retail_float_review, day1_source_recovery and ah_offer_reference_review.
End-of-merge passes: demand_review, capital_review, metric_source_review,
retail_float_review. Corrected historical AH offer inputs also reside in
ah_ipo/ah_study. Preserve exact sources/dates and the field-level change audit.

IPO Live public snapshot is 9 November (702 quotes/717 universe); historical
Database returns/AH/peer chart histories retain their recorded dates. Do not
stamp an old observation current. Database header is now Returns as of.
Database is compact with muted section bands. Eff. free float (shares) is
hidden without shifting backing formulas and removed from HTML detail. All
Excel cell notes/red markers are removed by the final remove_cell_notes stage
after database_desk. Eleven W_* inputs and native charts remain. No new BBG
requests. No Notes/Lock-up Excel sheets. Keep one heavy process at a time and
512 MiB Python/384 MiB Node limits. Updater must include new modules/batches.
Published to GitHub main on 10 November. All ten root/TO_NOMURA downloads
matched the checked release hashes. See data/release_state.json and
data/publication_20261110.json for the commit, checks and limits. Earlier
local-only entries below describe their original sessions.

## 9 November: Database premium links and restored A/H coverage

Database BT5:BT531 now uses bounded INDEX/MATCH against AH C/I. It follows
AH E4 Quotes (Stored/Bloomberg), with no additional Bloomberg requests.
Database BQ2 links to that source switch; BP2 says Quotes. Sorting AH rows
must not break the code-based lookup. Empty current prices cannot become zero.
AH E4 and H4 stay independent and default Stored; Database B2 remains All.
For live table values without long chart history, use E4 Bloomberg/H4 Stored.

AH now has 75 pairs. Restored 3228 KINWONG -> 603228.SS, 6727 TRANSWARP ->
688031.SS and 3757 ROBOTECHNIK -> 300757.SZ. Issuer filings confirm each map;
see data/update_20261109/mapping_sources.json and PDFs. All three had absent
canonical mappings even though the retained A/H snapshot knew them. The 717
monitor stocks were checked against that 208-pair snapshot, with no other
known omissions/conflicts. This is not a fresh all-market listing census.
New stored histories stop at 2 October to align the retained snapshot; the
prior 72 pairs and existing chart series are unchanged. Other financial inputs
were not refreshed. Keep provenance/date distinctions; do not call this live.

AH current H prices reuse IPO Live D by ticker when both quote switches are
Bloomberg; otherwise AH requests its own scalar LAST_PRICE. Stored values
are never substituted into a live branch. New pairs add six necessary short
history calls: totals are 151 short histories and 16 separately gated long
chart histories. Database adds none. Terminal speed/RAM are not measured.

The old monitor template stopped seeding AH Delta metadata after 68 pairs.
fix_monitor_requests now seeds identity/cache/date/entitlement metadata for
every pair and supplies display placeholders beyond the template extent.
Do not put ticker text in Cache start/Cache rows. Coverage validation in
market_universe rejects known missing/conflicting identities or absent history
records before a native build; source review is required to repair them.

Final native stage: ah_database_links after ah_identity_caps. Formula controls
are data/ah_link_formulas.json, authored and recalculated in a bounded Artifact
fixture. All changed sources and required inputs are in the standalone updater.
Checks: tools/test_ah_database_links.py, tools/test_ah_coverage_20261109.mjs,
plus native_desk, presentation_package and update_20261103. The dated link test
uses the Nov4 baseline saved in its parent staging folder; keep a before-copy
for future regression runs. Review: data/update_20261109/validation.json.
Native Excel opened without repair; no terminal Bloomberg test. Local only.

## 4 November: AH identities, class caps and live M60 checker

Excel AH now has A Company, B A code, C H code, D Sector, E Subsector,
F A share-class market cap (CNY millions), G H share-class market cap (HKD
millions), H IPO premium, I current premium, J/K/L 1D/7D/1M changes in pp.
Company names reuse Market Data, without extra Bloomberg name queries.
The 144 cap cells use BDP CURRENT_MARKET_CAP_SHARE_CLASS, gated by E4
Bloomberg; Stored displays a dash because no cap snapshots are available.
Do not substitute issuer-wide CUR_MKT_CAP for these class columns. RR233
coverage/units and live Bloomberg responses remain untested on a terminal.

M60 remains the independent checker's H code. O60 is the A-code override,
Q60 the IPO-price override. Known pairs resolve from the full AH list,
Database and Pipeline. P67/P70 are live A/H quotes, P68 FX, P72 current
premium and P73 A price versus H IPO price. The checker always uses live
scalar BDP calls, independently of E4, reusing roster live results when
available. No new BDH calls or preallocated add-in array ranges. Old M61,
M62 and M68/M72 addresses no longer apply; named outputs were rebound.

The roster, its table/filter, sector summaries, all AH-dependent references,
existing cell notes and three comparison-series title references moved together. Chart series,
observations and all unrelated database inputs are unchanged. Chart panels
are M:R, helpers S:X hidden. Company and both codes are frozen together.
External Bloomberg failures say BBG unavailable (caps: Unavailable); they
never become zero prices/caps or stored prices labelled as current.
No Notes or Excel Lock-up sheet was added.

Final native stage: ah_identity_caps.apply, after pipeline_peer_inputs.
Style and monitor cache passes now run in separate processes: the old
combined pass exceeded the 512 MiB guard during this release test. Do not
raise that limit. Both source changes and the new AH stage are embedded in
the standalone updater; full native rebuild passed under the same guard.
Use tools/test_ah_identity_caps.py plus Nov3 mode/native/package checks.
The Oct28 test hardcodes superseded AH coordinates; do not use it unchanged.
Review details: data/update_20261104. Historical data/HTML unchanged.
This release is local only; no GitHub publication was requested this turn.

## 3 November: Bloomberg modes and new offerings

This section supersedes the October defaults/array instructions below.
Database B2 defaults **All**, explicitly requested by the user. Selected/Off
remain optional. Scope is normalised once; Selected uses issuer codes and the
displayed peer codes. Five Screener H valuation fields reuse the database
issuer block; standalone H queries are reserved for pipeline-only codes. Off
also gates selected H/A forward requests. No new Bloomberg fields were added.
Out-of-scope values say Outside selection or Off, not ambiguous Not requested.

All 161 BDH anchors have **no preallocated multi-cell legacy CSE arrays**.
Bloomberg must own and resize its reply areas. Keep those zones empty. Retain
the 648 separate single-cell AH Delta array lookup calculations: they do not
occupy a Bloomberg reply zone. AH Quotes E4 and Charts H4 remain independent,
default Stored; 145 short histories serve 1D/7D/1M and 16 long chart calls are
guarded separately. Current prices still use scalar BDP LAST_PRICE. All-mode
valuation loading increases active requests relative to Selected by design;
actual terminal latency/RAM has not been measured.

527 database IPOs,717 Live stocks,72 A/H pairs,23 pipeline rows. New offerings:
0054,2065,2206,2681,7672,9621,9917;1821 is an introduction. Eight HKEX documents
were reviewed for terms, cornerstone legal names and percentages, sponsors,
lot size and timetable. No new final allocations/subscriptions are invented.
Other AP/PHIP membership remains Oct28. Market histories remain dated as in
the release state. CTG Hongkong/Macao tourism must not dedupe into CTG Duty-Free;
the HOSIN name variant and trailing PHIP class suffixes are handled explicitly.

data/pipeline_peers.json supplies reviewed business comparisons. Excel's
Screener P10 resolves these automatically for a pipeline selection; HTML cards
have Compare in Screener. Pinned companies lead the wider subsector ranking.
Comparison limitations are retained in the data; do not call every broad peer
an exact direct competitor. Introduction offer-only terms display N/A.

Final native stages: ah_live_requests, bloomberg_mode_repair,
pipeline_peer_inputs. Both new modules and peer inputs are in the standalone
updater. Use tools/test_update_20261103.py instead of the old AH test's CSE
expectations. data/update_20261103/validation.json records formula, package,
historical preservation, native Excel, browser and bounded Artifact checks.
Bloomberg live execution remains untested; this Mac is view-only. Validation
and source notes stay here, not in workbook tabs. See release_state publication
status/hash manifest for the exact delivery and GitHub commit.

## 29 October: Bloomberg A/H horizon repair

Published to GitHub main on 29 October with the user's explicit request.
All five downloaded deliverables passed SHA-256 verification; root Excel and
updater match TO_NOMURA. See `data/release_state.json` for the release commit.
Market observations and all accepted financial inputs are unchanged.

AH E4 is now **Quotes** (Stored/Bloomberg), H4 is **Charts** (Stored/Bloomberg).
Both default Stored. For a live table without long history requests, choose
E4 Bloomberg and leave H4 Stored. Current A/H prices use scalar BDP LAST_PRICE;
one FX quote is shared. The independent IPO-price checker still follows E4.

1D/7D/1M are premium changes in percentage points. All references use the H
quote date: previous H session, seven calendar days earlier, or one calendar
month earlier. A and FX observations are as-of the chosen H close, with the
existing independent entitlement factors. Do not change them into stock returns.
One short H history and one A history per pair plus one shared FX history serve
all three horizons (145 guarded BDH occurrences for 72 pairs, 55 calendar days).
Long chart requests (16 occurrences) only activate with H4 Bloomberg. Counts
are formula occurrences, not measured terminal requests or RAM benchmarks.

The final native stage is ah_live_requests.apply after excel_chart_refresh.
It declares bounded two-column native BDH array ranges; header/error/blank-safe
lookup scans are single-cell native arrays for older Excel compatibility.
Quote-date normalization handles serials, YYYYMMDD numbers/text and date text.
H/A/FX positions are shared per horizon instead of repeated nested searches.
Missing replies show No quote, No date, No history or Too new, not zero or a
silent error. Group averages exclude unavailable text. Do not restore blanket
IFERROR blanks or couple table and long-chart request switches.

The small control template is data/ah_live_controls.json, authored via Artifact.
Tests: tools/test_ah_live_requests.py plus native_desk, presentation_package
and update_20261028. All original data/chart caches and 62 unaffected ZIP parts
are identical. Native Excel opened the final package without repair; the AH
table, controls and charts were reviewed. Bloomberg execution remains untested
without an entitled terminal. Review evidence: data/ah_live_fix_20261029/.

## 28 October: new listing, daily A/H changes and all Excel charts

Published to GitHub main on 29 October with the user's explicit request.
The data release is dated 28 October. Root downloads and TO_NOMURA match; all
five downloaded files passed SHA-256 verification. Publication used an isolated
checkout, preserving the parent Git branch/index and unrelated work. See
`data/release_state.json` for the release commit. Future changes require their
own publication authorization.

527 database IPOs, 717 IPO Live stocks, 72 A/H pairs, 21 pipeline rows. DSBJ
(2384 / 002384.SZ) listed 28 October: offer HK$86.80, public/institutional
subscription 0.52x/3.17x, 50.00% cornerstone allocation, 20 allocation groups
comprising 24 separately named legal investors. Primary evidence and rejected
vendor observations are under `data/update_20261028/`; accepted inputs are
`data/batches/latest_listed_review_20261028.json`. 6157 and 3275 are postponed
under issuer filings. Official AP/PHIP membership was refreshed; unparsed new
financial terms remain missing. The existing 526 issuers' numeric fields are
unchanged. Historical lock-ups remain 161 events / 158 stocks.

IPO Live's dated snapshot has 702 valid quotes from a 717-stock request, with
latest date 28 October. Missing/stale/debut references do not enter the daily
average. This is not a complete historical refresh: 70 A/H pairs remain at
2 October, Transsion at 15 October, DSBJ at 28 October. DSBJ uses the completed
27 October FX daily close (28 October's UTC FX bar was unfinished). Peer
histories remain 2 October. No later point is fabricated.

AH table is A:I: A/H codes, sector, subsector, IPO/current premium, then 1D,
7D and 1M premium changes in percentage points. 1D uses the previous H trading
session before the H quote date, with A and FX as-of closes and existing
independent entitlement adjustments. First-day IPOs have no prior-H-session
change. Seven days and one month keep the existing calendar definitions.
Sector and subsector summaries below the roster average each available pair
change, excluding missing. J5 jumps to these groups.

The independent A-current-price / H-IPO-price checker is on AH J58:O73; L5
jumps there. M60 is numeric H code; M61 optional numeric A-code override;
M62 optional positive H IPO-price override. M64/M65 show effective A code / IPO
price. M68/M69/M70/M72/M73 show A price, CNYHKD, converted A price, A premium
vs H IPO, and A quote date. E4 selects Stored/Bloomberg for it and the AH view.
Known H codes resolve Database or Pipeline terms. Unknown/new A codes need
Bloomberg mode for a live price; Stored never borrows another pair's cache.
The checker has no BDH request or A-price history graph. Its named outputs
A_PX/A_FX/A_HKD/H_TRM now refer to AH. The main AH charts remain.

Screener's selected-company A-code helpers moved from F53/F54 to hidden
Calc AY53/AY54. Valuation Data references AY54, independently of the manual
AH checker. Its live PE/PS matrix moved A63:D69 to A52:D58. The old Screener
checker/history spill and drawing were removed. Preserve all eleven W_* names.

Final build stages after screener_desk: ah_desk_update, excel_chart_refresh.
`data/ah_update_layout.json` is a bounded Artifact-authored template. The chart
stage styles all native chart parts and uses two aligned AH panels: premium
above, A-share/CSI 300 returns below, sharing dates. Navy/teal/grey distinguish
semantics; comparison lines have separate colours. Tiny AH points keep a
new one-observation IPO visible. Do not smooth or fill gaps. Live bars use
Excel's dynamic negative-fill red and positive green. Peer charts share plot
alignment with compact dates. Chart series/formulas/caches are preserved.
Manual layout uses edge positions, not offsets from automatic layout (Microsoft
Office Open XML ST_LayoutMode implementation notes). The prior single dual-axis
AH chart instructions later in this document are superseded.

Memory fix: combine_bbg_sheets loads the canonical roster once rather than
parsing a 15 MB JSON file once for every issuer. Keep the staged native build
and Python 512 MiB / Node 384 MiB limits. Never rescue a failure by raising them.

Validation: test_update_20261028.py (72 pairs, 100 summary formulas, input edge
cases, all chart series preserved); test_native_desk.py (Bloomberg valuation
response fixtures and native structure); test_presentation_package.py (167,037
formula structures, source/data parity and package relationships); actual desk
scoring; test_html_update_20261028.mjs (432 SVG cases, 40 controls);
test_scope_update_20261028.mjs (6,775 scope/average observations); selected means.
The final native workbook opened without repair and Live/AH/Peer/Screener areas
were inspected. This Mac is view-only; actual Bloomberg execution and mode
switching are not certified. Small final Artifact projections are under
out/update_20261028. Source review and formula notes stay outside the workbook.

`tools/package_update_20261028.py` is the date-specific local package utility.
It validates embedded source/data parity, prior-number preservation and hashes,
then installs only requested files with --install. It never publishes or
removes unrelated studies. Keep the previous Word studies untouched.

## 22 October: request load and compact Screener

Published to GitHub main on 22 October with the user's explicit authorization.
Root download files and TO_NOMURA contain the same verified release. Future
changes need their own publication authorization. Market observations were not
refreshed.

Database B2 controls live valuations: **Selected** (default: Screener company
and its displayed comparisons), **All**, or **Off**. BBG Verify B2 defaults
**Off**; On explicitly enables its 5,911 BDP/BDH function occurrences. Those
verification calls and 3,693 valuation occurrences previously lacked an on/off
guard. Counts are formula occurrences, not measured terminal/network requests.
TTM BQL is now only a fallback for a nonnumeric BDP response. Selected H values
reuse the database issuer block; pipeline-only H codes retain their own fallback.
All eight-row BQL response areas, field-header extraction and zero/negative
valuation handling remain intact. No actual Bloomberg terminal test is available.

AH Recent now covers all 71 roster pairs, including 9976, 9607 and 2636, and uses
one shared FX history: 143 guarded BDH calls versus 204 covering only 68 pairs.
The AH Compare sheet factors 52,808 repeated COUNT calls into four helper cells,
plus shared minimum/maximum/first-date positions. This changes computation,
not the observations or entitlement adjustments. Do not remove the hidden saved
history sheets: their constant cells do not issue Bloomberg requests.

Screener B5 remains the code/pipeline selector. D7:D14 now contains database
attributes, F7:F14 contains overrides; effective values are on hidden
Calc (scoring engine)!AX7:AX14. Selected-deal context is I7:L14. Filters are
P7 ranking, P8 cornerstone text, P9 A-share filter, P10 included codes and P11
comparison count. The old G5 helper moved to Calc!AX5. Preserve the explicit
reference map in `ipo_lib/screener_desk.py`; never restore old D18/B16 references
in tests or future patches. W_* inputs remain AU2:AU12.

HTML comparisons have endpoint codes/values, full dated legends and click/hover
focus. Real missing observations remain gaps. Premium + CSI uses aligned upper
and lower plots sharing dates, avoiding two return scales overlaid together.
HTML Screener also shows one selected analysis at a time. Sector scope, exclusive
average modes and six-line pagination remain mandatory.

Final stages: `request_efficiency`, then `screener_desk`. Small Artifact templates
are `data/request_controls.json` and `data/screener_desk_layout.json`; graft them
with native XML. Checks: `tools/test_request_efficiency.py`,
`tools/test_native_desk.py`, `tools/test_desk_scoring.py`,
`tools/test_presentation_package.py`, `tools/test_efficiency_html.mjs`,
`tools/test_comparison_scope.mjs`, `tools/test_selected_averages.mjs`.
The new tests supersede earlier date-specific layout assertions.

Bloomberg's primary documentation confirms BDP for a streaming last price:
`=IF(A8="","",BDP(A8,"LAST_PRICE"))`. BDH requests historical data. Source:
[Bloomberg Open API Core Developer Guide, §15.1 and §15.4](https://data.bloomberglp.com/professional/sites/4/BLPAPI-Core-Developer-Guide.pdf).
The guide is dated 2016; do not infer current default update intervals from it.
Changing workbook query scopes is not a measured speed benchmark.

## What the user wants

The user works in Nomura sales/trading. The deliverables are a professional Excel
workbook and a self-contained offline HTML dashboard. Clear and tidy comes first.
Use Nomura-inspired red, white space, grey and charcoal, with distinct section
colours and green/red performance changes. Latest feedback rejects brick red and
large red blocks in Screener. The working accent CB2125 is sampled from the red
signature graphic in Nomura's official Americas recruiting brochure, page 15;
it is not asserted as an official sRGB brand specification. Do not use the
Nomura Plus editorial palette. No large title at the top of each Excel tab.
Screener uses a pale-grey form and table header, with two clear input/context
areas. Retain useful Database section colours and comparison chart colours.
Avoid decorative cards, oversized merged areas, repeated explanations and generic
footnotes. Put methods and unresolved review notes in repository documents.
Preserve all data/formulas during design-only changes, and prove preservation.

Excel order: IPO Live, AH, Peer Trades, Screener, Database, Pipeline, leagues and
support. No Excel Lock-up, Analogs or Notes tabs. Keep Lock-up analysis in HTML and the
A/H research in Word. Screener freezes its first two columns. Support and helper
tabs stay at the back/hidden. Do not delete other research in TO_NOMURA.

## Current controls and definitions

| View | Controls / meaning |
|---|---|
| IPO Live | B4 Stored/Bloomberg; B5 Sector/Subsector; H34 subsector chart's broad sector. LAST_PRICE and PX_YEST_CLOSE. Daily return needs a real previous trading close: no offer-price substitution on IPO day. Stale/missing quotes do not enter daily averages. |
| AH | B4 chart pair; E4 Quotes Stored/Bloomberg; H4 independent Charts source. A:I roster includes 1D/7D/1M premium changes in pp. J5 jumps to group averages; L5 to independent IPO-price checker. |
| AH charts | Aligned premium and A-share/CSI return panels, common observed dates. Bloomberg requests through TODAY; Stored retains per-pair dates. No invented points or cosmetic interpolation. Reviewed split/bonus factors align each leg on its own ex date. |
| Peer Trades | B3 named direct product-peer pair; F3 source; H3 horizon; F4/H4 custom dates. Return spread = A minus B price return in percentage points, both rebased at their first common observed session. Keep the product overlap/mix distinction. |
| Screener | B5 is code-first: numeric-sorted H-code dropdown plus uncoded pipeline names; E5:L5 shows the resolved company. Free typing still accepts company names, leading zeros and Bloomberg tickers; retain exact numeric aliases such as 9607. Calc AY53 reads Database BQ (selected A code); AY54 is its ticker. The eleven W_* named model inputs now live in hidden Calc (scoring engine)!AU2:AU12, with names/descriptions in AT/AV. The final workbook has no Notes sheet. Never overwrite these inputs with prose. |
| Screener form | D7:D14 shows database inputs; F7:F14 contains overrides. Effective calculations are Calc!AX7:AX14. B5:C5 is the code/pipeline selector; E5:L5 shows the resolved company. Selected-deal context is I7:L14; filters are P7:P11. Top titles are hidden; the real snapshot date stays visible. |
| Database fundamentals | BJ/BL: live TTM P/E/P/S. BM:BO: NTM P/E, FY2027 P/E, FY2027 P/S. Screener BE/BG/BH:BJ mirrors these. Historical IPO multiples remain separate. |
| HTML comparisons | Active sector/subsector/search filters restrict both individual lines and mean inputs. Select all selects only that scope. Stocks, Selected average and Sector averages are mutually exclusive views. Six lines per page with full legend/tooltip. Means use **only checked stocks**, each stock one weight; multiple selected expiries of one stock are averaged within that stock first. Missing is excluded, not zero. |
| Lock-up (HTML only) | Historical, source-confirmed cornerstone expiries with complete ±30 HK-session endpoints. 161 events / 158 stocks in the 17 October release, prices through 2 October. Future/undated/ambiguous dates and incomplete or unverified price windows are excluded, not blank rows. Interior price gaps remain visible. Date shown is the last day locked; day 0 is the last HK session on/before it. |
| IPO returns | 1w/1m/3m are 5/21/63 traded sessions after debut. Ex-pop table returns start at day-1 close. Offer returns start at the offer price. Price performance excludes cash dividends. |

## Data authority and refresh dependencies

`data/deals.json` is the canonical listed database. `data/batches/` contains inputs
and accepted reviews; `_prov` records source and confidence. Do not only edit the
canonical JSON: a merge would undo it. A newly listed company needs the allotment
roster seed, accepted primary fields, classification, code mapping, dates and
price/horizon inputs. A new A/H pair additionally needs A and H caches, an
`ah_study` record and regenerated monitor/reference metadata. Validate every new
pair, not just the default chart. Keep the core IPO sample separate from legacy
monitor-only listings in `market_supplement.json`.

For a launched deal, retain the prospectus code, offer period, price range, share
count and expected listing date. Pipeline uses both official AP/PHIP feeds and
`newlistings.json`. `pipeline_dedupe` excludes listed companies and applies filed
withdrawal/postponement records. Unconfirmed press-only ideas are Watchlist,
separate from active offerings. Its status-check date is independent of market
data dates. Refreshing a new listing does not refresh all older price histories.

Important accepted batch: `latest_listed_review_20261015.json`. It includes ESWIN,
Longsys/Red Avenue mapping corrections and Transsion. Merge it before derived
arithmetic; `review_quote_guard` prevents its old prices overriding newer quotes.
2636: offer 35.30, public/institutional subscription 4.46x/2.55x, 86,648,300 base
shares. The 12,997,200 over-allocation is **not** exercised greenshoe. Lock-up last
day 14-Apr-2027. Cornerstone legal funds are distinct; manager aliases are explicit.
FY2025 attributable profit and revenue use the prospectus RMB0.8605/HKD conversion.
Sources, SHA256 hashes and the new market observations are under
`data/final_review_20261015/`. Do not use the erroneous vendor market-cap figure.

Corporate actions are not permission to invent smooth histories. Keep raw prices
and apply verified entitlement factors; record missing or incompatible dates.
The HTML sample is selected by `historical_lockups.historical_events` using
`data/lockup_date_review.json`. New code/date/source-hash combinations need primary
review before appearing. An elapsed date alone is not confirmation. A generic
six-month phrase without an exact end date/inclusive start remains excluded.
Subsequent amendments take precedence over the original schedule.
`data/lockup_amendments.json` blocks six issuer-level dates (2565, 2567, 2592,
2629, 2655, 2889) pending holder-specific reconciliation of filed extensions.
Do not restore them from an old prospectus. The targeted English/Chinese
amendment search is not an exhaustive legal-title search for every issuer.
Preserve `data/lockup_review_20261017` (source pages, listing-date proofs, prior
windows and independent price checks). 6911's 21-Dec-2024 row is a controller
restriction; its cornerstone date is 21-Jun-2024. The parser now stops at the
controller-group header. Do not revert the category or replace a reviewed
complete 30-session history while refreshing an incomplete legacy seven-day
window. Keep the full evidence internally, including excluded records.

## Bloomberg valuation contract

TTM PE/PS use scalar `BDP(…, "PE_RATIO")` / `PX_TO_SALES_RATIO`, with separate BQL
fallback areas. The user's expressions are:

```
pe_ratio(fpt=ltm, fpo=0, ae=a)
px_to_sales_ratio(fpt=ltm)
pe_ratio(fpt=ltm, fpo=1, ae=e)
pe_ratio(fpt=a, fpr=2027, ae=e)
px_to_sales_ratio(fpt=a, fpr=2027, ae=e)
```

Preserve eight-row response zones and field-header extraction: numeric date/year
metadata must not be mistaken for a multiple. Preserve zero/negative replies.
Unavailable remains Unavailable; do not substitute an IPO multiple. Do not add @,
INDEX/MATCH wrappers to historical BDH calls without proving response behaviour.
Actual Bloomberg add-in execution is not available on this Mac. Formula fixtures
and a clean native Excel open do not certify live replies. FY2027 is an explicit
estimate year; review its rollover deliberately rather than silently relabelling it.

## Rebuild, refresh and release

Read `ipo.py` stage order before a full refresh. Normal commands:

```
python ipo.py status
python ipo.py refresh
python ipo.py build
python ipo.py check
```

If a provider fails, retain its dated good cache and report the failure; do not
label the entire dataset current. After A/H updates, run `prepare_monitor_data`
and `prepare_ah_reference`. The standalone `hk_ipo.py update` performs the full
refresh/build workflow; `build` only reproduces stored data. It preserves an
existing persistent data folder, so use a clean folder to reproduce a release.

Large workbooks must use `staged_native_build`: core and monitors in separate
processes; native joining; peer history; colours; presentation; reflow; request
guards; chart axes; CSI combination; desk release; sector release; final polish; desk theme; remove Notes.
Apply each structural patch once to a fresh baseline. Never re-import/export the
full workbook for cosmetic work: unsupported native chart/Excel features matter.
The `ah_chart_style` stage must run after `desk_theme` and `remove_notes`:
navy premium, teal A-share return, amber dashed CSI 300, explicit axis titles and
top legends. Its first chart starts below the frozen header so the chart scrolls
as one object. Otherwise the generic theme overrides the semantic line colors.
Use `data/ah_chart_style.json`, authored by `tools/create_ah_chart_style.mjs`.
HTML uses the same three styles in a full-width combined panel and distinct
comparison colors/line styles. Preserve the underlying observations and gaps.

New layout pieces are authored with Artifact Tool and grafted without changing
business data. Use small cached projections for rendering.

For release QA, set `IPO_QA_BASELINES=1` before the staged build, then run
`tools/run_release_checks.py` sequentially. It checks native XML/relationships,
valuation fixtures, Screener scoring, prices/returns, sector math and style-only
preservation. Also run `tools/test_selected_averages.mjs` and
`tools/test_sector_comparisons.mjs`, `tools/test_comparison_scope.mjs` and
`tools/test_historical_lockups.py`. `tools/render_comparison_scope.mjs` checks and
renders the actual SVG functions without launching a browser. Render changed
views, and open the exact
final workbook in native Excel to check for repair. Do not claim browser/native
checks that were not actually performed. Test dates/horizons with actual and
missing observations, zero/negative responses and newly appended records.

Bundle with `ipo_lib/make_bundle.py`. Confirm it includes every new module,
template, cache and accepted source batch, including desk_theme.json / desk_theme.py and note_weight_layout.json / remove_notes.py. Deliver Excel, HTML, ZIP and updater
in TO_NOMURA and the existing GitHub root aliases. Do not overwrite unrelated
PCA/research files. Preserve Word studies. Compare hashes after copying and verify
the pushed commit. Keep audit CSV/JSON outside Excel. Update `release_state.json`
and this handover when controls, conventions, coverage or known limits change.
`tools/package_chart_scope.py` reproduces the archived 17 October HTML-only
release and pins that older Excel hash. Do not use it to package the current
workbook. Keep its historical validation record.

The 19 October presentation-only release uses `tools/package_ah_readability.py`.
Its baseline is the 17 October workbook. Only two A/H chart parts and the first
chart's top drawing anchor change; every worksheet and native formula is
byte-identical. `tools/test_ah_market_render.mjs` checks all 71 pairs at desktop
and narrow widths and compares the entire embedded dataset to the prior HTML.
These are actual SVG-function checks, not a browser rendering certification.

## Known limits to retain, not conceal

The 16 October taxonomy review retains the nine broad sectors and six Technology
groups as a practical daily-monitoring framework; it is not an endorsement of
every stock assignment or a claim that all members are direct peers. See
`data/taxonomy_review_20261016.json` for source-backed recommendations and boundary
issues. The review did not reclassify securities. In particular 2477 (WellCell)
is currently incorrectly in commercial biopharma and 2321 (Swang Chai Chuan)
incorrectly in oil/gas/utilities. Correct the persistent classification inputs,
canonical data and all derived monitor/HTML/Excel outputs together when applying
the recommendations; do not fix only a displayed workbook cell.

The last full numeric audit had 273 annual revenue/profit entries needing fresh
primary-row confirmation, 119 unresolved cornerstone name aliases in the earlier
filing-name audit. The 67 undated lock-up events are now internal evidence only,
along with 70 dates whose precise boundary needs confirmation. Twenty-six other
past, date-confirmed events lack a finished or independently checked 30-session
price window. These exclusions make the visible sample selective; do not describe
it as every IPO or an unbiased estimate of an expiry effect. The audit JSON/CSV is the
authority for current counts. Internal arithmetic consistency is not proof of
all underlying inputs. Older A/H and peer histories can be older than the newest
Live/new-listing quote. Keep their actual dates visible. Word studies are separate
dated research and are not automatically rewritten by a data refresh.

## 20 October: code selector and single-analysis A/H view

Apply `screener_code_selector` after the existing final native stages. It uses
`data/screener_code_layout.json` (Artifact-authored), creates AllTargetCodes in
hidden Calc AW3 onward, and retains SelectedDeal and all downstream scoring
formulas. B5 accepts 9607, 09607, 9607 HK Equity, exact names and pipeline names.
E5:F5 displays the matched company or Code not found. HTML Screener also puts the
code finder first, with code-valued suggestions and a visible invalid-query state.

HTML A/H shows one full-width analysis at a time: Premium (default), Premium +
CSI 300, A-share vs CSI around IPO, prices in HKD, or performance from first open.
Premium alone starts at listing and scales to its observed range; CSI uses its
explicit separate return axis. No smoothing or observation changes. Summary
changes are seven **calendar days** and one calendar month (existing definition),
in percentage points. The table is bounded; comparisons retain scoped selections,
exclusive stock/average modes and six-line pages. Company-history dates remain
pair-specific. The around-IPO analysis has its own fixed window.

Check `tools/test_screener_code.py`, `tools/test_screener_ah_html.mjs`, native desk,
package and comparison checks. 1,595 identifier formula cases; 426 actual SVG
cases; 40 detail-control cases. These HTML checks use a small DOM adapter, not a
fresh browser visual run. Native Excel opens without repair; the Mac is View Only,
so interactive code edits and Bloomberg responses are not certified live.
