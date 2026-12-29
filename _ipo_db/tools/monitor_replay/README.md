# IPO Live and A/H recalculation tests

Run these from the project directory after a staged native build. The cases use the 23 December 2026 snapshot and 29 December test tape. Keep them separate from the distribution files. They exercise the actual downstream formulas with controlled prices, timestamps, and FX inputs. They cannot certify Bloomberg entitlements or Microsoft Excel behavior.

1. Run `python tools/monitor_replay/make_cases.py` to create five small workbooks under `out/monitor_cases`. They test spot and prior prices, missing history, stale FX, stored prices, and a simulated return to trading for all 25 previously suspended names.
2. Recalculate the five case files in a separate headless LibreOffice Calc profile and save XLSX copies under `out/monitor_cases/done`. Never resave the delivery workbook through Calc.
3. Run `python tools/monitor_replay/check_cases.py` to check sorted identities, premium and spread calculations, the selected issuer, synthetic cap and corporate-action inputs, benchmarks, sector and subsector summaries, and chart points.
4. Run `node --max-old-space-size=384 tools/monitor_replay/selection_probe.cjs` with local Playwright installed for the offline browser checks. Also run the full release tests in START_HERE.md.

Keep the quote fixtures and calendar checks dated. Replace the expected dates, tape and cohort counts when preparing tests for another release. The edge case deliberately removes the previous joint close and uses a fixed rate to test the dependency on missing data. The resumed case injects a positive move for each of the 25 stocks. Neither is a report of actual market moves. The scripts are single-process checks and use the project memory limits.
