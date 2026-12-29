# Bloomberg Price Alarm for Excel

[Download the workbook](https://github.com/kennytam-code/code/raw/refs/heads/main/price_alarm/excel/Bloomberg_Price_Alarm.xlsm) · [Copy the main VBA module](PriceAlarmVBA.txt) · [Copy the workbook events](ThisWorkbook.txt)

The workbook includes both VBA modules. Open it in desktop Excel on a Bloomberg workstation with the Excel add-in available. Review the code and follow your organisation’s macro policy. Select an enabled row and press **Test voice** to check speech. Press **Start** to begin monitoring.

## Watchlist

| Section | What to enter | Example |
| --- | --- | --- |
| ADR ticker | ADR, local listing, FX ticker and local shares per ADR | TSM traded below 6%, ask below 5.01%, bid above 6.99% |
| Stock ticker | Full Bloomberg equity ticker, measure, direction and level | `5 HK Equity` is set to Day % and 3%. Its direction is **Off**. |

**Stocks** start switched off. A disabled stock makes no quote requests and generates no alerts. Choose **Day %** for the percentage change from the previous close, **Price change** for the difference in trading currency, or **Price level** for the current price. Select a direction in column E to enable that row.

**New ADR** reveals three linked rows above the stocks. Enter the pair details once on the traded row. Use an FX quote expressed in local currency per unit of ADR currency. The premium is the ADR price times FX, divided by the share ratio and local price, less one, expressed as a percentage. Ask uses the local bid and bid uses the local ask. **Quote fields** shows the underlying Bloomberg fields.

**Crosses** works in either direction. Enter `6%;7%` for two levels. The first observation establishes a baseline unless it lands exactly on a level. **Above** and **Below** are strict and can alert on the first reading. **At or above** and **At or below** include equality. **Both** is for signed stock changes such as `3%;-3%`.

Monitoring starts at 09:00 and ends at 10:00 on the computer’s clock by default. Set equal times for all-day monitoring. Keep the workbook open. The daily cap applies separately to each level. A jump past two levels in one row produces one announcement. Save the workbook before closing to retain counts.

## Replacing the VBA

1. Open this workbook’s VBA project. Replace the contents of the standard module named `PriceAlarmVBA` with [PriceAlarmVBA.txt](PriceAlarmVBA.txt).
2. Replace the workbook event procedures in `ThisWorkbook` with [ThisWorkbook.txt](ThisWorkbook.txt). Keep any other custom procedures you need.
3. Save as a macro-enabled workbook and reopen it. Run `SelfTest` to check the threshold and time-window rules.

The code depends on this workbook’s Watchlist, Config and Log layout.
