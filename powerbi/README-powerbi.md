# Power BI dashboard build (5 minutes)
Data is seeded synthetic, labelled as such.
1. Power BI Desktop > Get Data > Text/CSV > data/order_lines_synthetic.csv
2. Create Date table: Modeling > New Table: Date = CALENDAR(MIN(order_lines_synthetic[order_date]), MAX(order_lines_synthetic[order_date]))
3. Relate Date[Date] -> order_lines_synthetic[order_date]
4. Paste measures from DAX-measures.dax (Modeling > New Measure, one by one)
5. Page 1 Executive: cards Total Sales / Profit Margin % / Total Orders / Loss Line %; line chart monthly Total Sales; bar by category; bar by region; slicers year, region, category
6. Page 2 Discount economics: table discount band vs margin (outputs/discount_bands.csv), scatter discount vs profit
7. Save as Sales-Performance.pbix in this folder and commit it.
