# Research Brief (research)

## Job type
research

## Research questions
- Q1: (KPIs) How good is delivery performance overall? Measured by on-time rate, average and 90th-percentile lead time, and share of late orders, broken down by month, lane (seller state to customer state), seller and product category.
- Q2: (root cause) For late orders, is the main cause the seller (slow handover to the carrier) or the carrier (slow transit)? Which few sellers and which few lanes account for most late orders (Pareto, 80% cut-off)?
- Q3: (customer impact) How much does the average review score fall when an order is late? Compared across three lateness bands: on time or early, 1 to 3 days late, more than 3 days late.
- Q4: (recommendations) What three concrete actions would fix the biggest problems first? Each action must cite a number from Q1 to Q3.

## Answer standard
- Answered: the numbers are computed from the cleaned data with the definitions below. For Q4, each of the three actions cites a number from Q1 to Q3 and adds no new calculation.
- Partly answered: the data is thin for part of the question (for example too few orders in some groups, or many orders lacking a needed date). The report states exactly what is missing and how many orders it affects.
- Not answerable: the dates or review scores needed are largely missing, so the definition cannot be applied.

## Definitions
- Delay (whole days) = calendar date of actual delivery minus estimated delivery date (time of day ignored, because the estimated date has none). Positive means late. A parcel delivered on the estimated date, at any hour, is on time.
- Orders with items in more than one product category are left out of the category breakdown (T3, C3) only. Their number is reported. They stay in every other table.
- Reviews: if an order has more than one review, only the most recent review is used for the review-score analysis. The number of dropped reviews is logged.
- On time = delay of 0 or less. Late = delay greater than 0.
- Seller handling time = handed to carrier minus purchase approved.
- Carrier transit time = delivered minus handed to carrier.
- Lead time = delivered minus purchase.
- Lane = seller state to customer state.
- Counting unit: KPIs count each order once. The fact table has one row per order item.
- Main cause of a late order: each stage (seller handling, carrier transit) is compared with the median time of that stage on the same lane. The stage that exceeds its lane median by more is the main cause (seller or carrier).
- Lateness bands for Q3: on time or early (delay 0 or less), 1 to 3 days late (delay above 0 and up to 3), more than 3 days late (delay above 3).
- Pareto group: the smallest set of sellers (or lanes), ranked by number of late orders, that together account for 80% of late orders.
- Month = month of purchase. Product category = English category name from the translation file.

## Assumptions
- Only orders with status "delivered" and complete date fields are kept. Everything removed is counted and logged by reason. [confirmed]
- Orders with items from more than one seller stay in the overall KPIs but are excluded from the seller, lane and root-cause analysis. Their number is reported. [confirmed]
- Sellers are ranked only if they have 30 or more delivered orders. The number of sellers left out is reported. [confirmed]
- The root-cause rule above (excess over lane median) is the agreed way to split seller from carrier delay. [confirmed]
- The geolocation table is cleaned (average coordinates per zip code) and recorded in the data-quality log, but no question uses it. [inferred]
- Data-quality checks cover: negative durations, delivery before purchase, estimated delivery before purchase, extreme outliers, duplicate reviews. Each is logged with what was found, what was fixed and why. [inferred]
- The three rules above on whole-day delay, multi-category orders and duplicate reviews were agreed by the owner after the scout's digests. [confirmed]
- The dataset licence (recorded as CC BY-NC-SA 4.0) and Kaggle version are not verified. [inferred]
- The dataset is the Olist Brazilian E-Commerce Public Dataset (9 CSV files, owner's own download from Kaggle). [inferred]

## Scope
Brazil, Olist marketplace orders as covered by the dataset (about 100,000 orders, 2016 to 2018), delivered orders only.

## Out of scope
- Distance, maps or any analysis that uses geolocation coordinates.
- Payment values, freight cost and profitability.
- Cancelled, unavailable or otherwise undelivered orders (only counted and logged).
- New data sources beyond the Olist files.
- The report states that this is e-commerce parcel delivery, not full-truckload freight: operations quality methods are applied to a parcel network.

## Size estimate
About half a day. The table joins, the data-quality checks and the independent second calculation of key steps drive the size.

## Deliverable
Excel workbook and written report. No Power BI.

## Report spec
- T0 (table): Data-quality log: what was found, fixed or removed, and why, with counts | supports Q1 to Q4
- T1 (table): Headline KPIs: on-time rate, mean and 90th-percentile lead time, share of late orders | answers Q1
- C1 (chart): Monthly on-time rate and late share, line chart | answers Q1
- T2 (table): KPIs by lane | answers Q1
- C2 (chart): Best and worst lanes by on-time rate, bar chart | answers Q1
- T3 (table): KPIs by product category | answers Q1
- C3 (chart): Product categories compared on on-time rate, bar chart | answers Q1
- T4 (table): KPIs by seller (30 or more orders) | answers Q1
- C4 (chart): Share of late orders caused mainly by the seller versus the carrier | answers Q2
- C5 (chart): Pareto of late orders by seller, with the 80% line | answers Q2
- C6 (chart): Pareto of late orders by lane, with the 80% line | answers Q2
- T5 (table): The sellers and lanes that make up the 80% group | answers Q2
- T6 (table): Average review score by lateness band | answers Q3
- C7 (chart): Average review score by lateness band, bar chart | answers Q3
- T7 (table): Three recommended actions, each with its supporting number | answers Q4
