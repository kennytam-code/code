# Bloomberg Price Alarm for Excel

[Download the workbook](https://github.com/kennytam-code/code/raw/refs/heads/main/price_alarm/excel/Bloomberg_Price_Alarm.xlsm) · [Copy the VBA module](PriceAlarmVBA.txt) · [Copy the workbook events](ThisWorkbook.txt)

Open the workbook in desktop Excel on a Bloomberg workstation with the Excel add-in running. Follow your organisation’s macro policy. Both VBA modules are already included. Select an active row and click **Test voice**, then click **Start**. Keep Excel open, awake and able to run macros.

## Watchlist

**D to G** show the premium, ADR price, futures or local price and FX rate side by side. The traded row uses the two last prices. The ask row pairs the ADR ask with the futures bid. The bid row pairs the ADR bid with the futures ask. The FX rate is the one used in that row’s calculation. A dash means a required quote is unavailable.

| Row | Measure | Alert if | Hours | Timed read | Read at |
| --- | --- | --- | --- | --- | --- |
| 5 | TSM traded premium | Below 6.00% | Both | On | 17:26 |
| 6 | TSM ask premium | Below 5.01% | Both | Off | — |
| 7 | TSM bid premium | Above 6.99% | Both | Off | — |
| 43 | 5 HK Equity, Day % | Off | All day | Off | — |

## Choosing a daily reading

1. Select **On** or **Off** in **Timed read** (M). Off keeps the time saved and leaves level alerts unchanged.
2. Enter a time such as `17:26` in **Read at** (N) using the computer’s local clock. The time must fall within the row’s selected hours. A blank time prompts **Set read time**.
3. Use **Alert if** (H) and **Levels** (I) for price alarms. Set H to **Off** and M to **On** for a daily reading alone. Set both to **Off** to silence the row. Disabled stocks stop requesting quotes. ADR quotes stay visible.

For example, with M5 set to **On** and N5 set to **17:26**, a traded premium of 6.25% produces “TSM traded premium at 6.25 percent” even if the 6% threshold has never been breached. To switch to 18:30, edit N5. To pause the reading, turn M5 off.

A scheduled reading uses no threshold allowance. When both occur on the same check, one message covers both. The alarm retries a missing quote within the minute and skips it if a valid reading never arrives. A sleeping computer or busy Excel session can miss a timed reading. Mute keeps the log and silences speech.

## Trading hours

**Hours** in L applies to one row. Choose **Window 1**, **Window 2**, **Both** or **All day**. New stocks default to All day with both alerts off.

The times in **G2:H2** and **I2:J2** use the computer’s local clock. Window 1 runs from **10:00 to 13:45**. Window 2 runs from **15:25 to 05:00** the following morning. The start is included and the end is excluded. Clear both times to disable a window. A half-filled pair is inactive. Matching start and end times cover the full day. These are fixed daily schedules with no holiday or daylight-saving adjustment for other markets.

## Levels and repeats

- **Below** and **Above** exclude equality and can fire on the first valid reading. **At or below** and **At or above** include equality.
- **Crosses** works in either direction. Enter `6%;7%` for two premium levels. The first reading sets the baseline unless it touches a level. A jump through multiple levels on one row gives one announcement and records each hit.
- **Pullback** in J is measured in percentage points for premiums and Day %, or price units for price measures. Enter `0.25` for a quarter point. With Below 6%, a 0.25 pullback and **Max/day** of 2, a reading of 5.95% alerts once. The premium must recover to at least 6.25% before another drop below 6% can alert.
- **Max/day** in K applies separately to each level. The default of 1 prevents further threshold alerts that day. Both windows share the same counts. Counts reset at local midnight, including during an overnight window. Save before closing to retain counts and timed readings. **Reset counts** rearms thresholds and preserves scheduled reading history.
- Config holds the voice switch, check interval and defaults for blank pullback and daily limit cells. All tickers, times and alert rules are editable on Watchlist.

## Adding instruments

**New ADR** reveals a linked group of three rows. Enter the full Bloomberg ADR ticker in B, futures or local ticker in Q, FX ticker in R and local shares per ADR in S on the first row. Use local currency per unit of ADR currency. The premium in percentage points is `100 × (ADR price × FX ÷ shares per ADR ÷ local price − 1)`. **Quote fields** shows the editable Bloomberg fields in U to W.

For a **stock**, E to G show its last price, previous close and change. Enter a full ticker such as `5 HK Equity` in the stock section. **Day %** measures the percentage move from the previous close. **Price change** measures the move in trading currency. **Price level** uses the last price. The stock direction **Both** is for signed changes such as `3%;-3%`. No FX or share ratio is required.

## Replacing the code

Use the matching workbook from this folder. Earlier versions have a different column layout. Its hidden AlarmState sheet stores counts, row status and the most recent scheduled reading for each row.

1. Replace the contents of the standard module named `PriceAlarmVBA` with [PriceAlarmVBA.txt](PriceAlarmVBA.txt).
2. Replace the corresponding event procedures in `ThisWorkbook` with [ThisWorkbook.txt](ThisWorkbook.txt). Preserve any unrelated procedures.
3. Save as an Excel macro-enabled workbook, reopen it and run **SelfTest** to check the threshold and timing rules. Confirm live quotes and audio on the intended workstation.
