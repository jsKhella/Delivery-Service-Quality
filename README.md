# Delivery Service Quality on a Parcel Network

*On-time performance, root causes of lateness and customer impact in the Olist marketplace* 

In this large Brazilian e-commerce network, most late deliveries come from slow carrier transit and are concentrated in a few lanes, and the lateness is costly: orders more than 3 days late score less than half as well in customer reviews as on-time orders. 

## Key result
Average review score is 4.29 for orders delivered on time or early, 3.29 for orders 1 to 3 days late, and 1.85 for orders more than 3 days late: a drop of about 2.44 points. These are averages across groups, not proof that lateness alone causes the low scores. Overall, 93.2% of the 96,455 delivered orders arrived on time.

## Methodology

1. Nine public files were joined into one clean table with one row per delivered order. Every removal was counted and logged.
2. Delay was measured in whole days as the delivery date minus the estimated date; the three lateness bands and all indicators were fixed before any data was seen.
3. Late orders were split into seller-caused and carrier-caused by comparing each stage with the median time of that stage on the same lane. Late orders were ranked to find the sellers and lanes behind 80% of them (Pareto).
4. Average review scores were compared across the three lateness bands.
5. Every key step was recomputed independently with a different method, and the two results had to agree.

## Sources

Olist Brazilian E-Commerce Public Dataset, 9 CSV files, published on Kaggle: <https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce>. The licence was recorded as CC BY-NC-SA 4.0 but not verified, and the dataset version is unknown. This is parcel delivery, not full-truckload freight.

## Key assumptions

| Assumption                  | Choice                                                                                                      |
| --------------------------- | ----------------------------------------------------------------------------------------------------------- |
| Delay                       | Whole calendar days: delivery date minus estimated date. Delivered on the estimated date counts as on time. |
| Orders kept                 | Status "delivered" with all dates present (96,455 of 99,441 raw orders).                                    |
| Multi-seller orders (1,275) | Kept in overall figures, left out of seller, lane and cause analysis.                                       |
| Multi-category orders (780) | Left out of the category tables only.                                                                       |
| Seller ranking              | Only sellers with 30 or more orders (615 of 2,948).                                                         |
| Main cause of a late order  | The stage (seller handling or carrier transit) that exceeds its lane median by more.                        |
| Reviews                     | Latest review per order (646 orders have no review).                                                        |

## Repository map

```
README.md          this page
DECISIONS.md       the analytical decisions, each with its record and reasons
VERIFICATION.md    how every number was checked, and what that does not prove
report/            the report (PDF, Word, Excel), its full tables and charts
data/              where each source comes from, its columns, small samples
REPRODUCIBILITY/   code in run order, and scripts to download the data and recompute every number
```

## Reproducibility folder

`REPRODUCIBILITY/` holds the sources as links and fingerprints (no data copies), each step's final code in run order, the approved plan, the exact package versions, and `reproduce.py`, which re-runs every step and compares every number with the report. To use it:

1. Install Python (the version is in `REPRODUCIBILITY/python_version.txt`).
2. Open a terminal in the `REPRODUCIBILITY` folder and run `python -m pip install -r requirements.txt`.
3. Run `python get_data.py`. The Kaggle files need a free Kaggle login, so if the download is refused, download the 9 files from the page above and place them where the script says.
4. Run `python reproduce.py`. It ends with **REPRODUCED** if every number matches, or lists exactly what differs.

A step-by-step version is in `REPRODUCIBILITY/README.md`.

## Limitations

Fragility factors, from largest to smallest influence on the results; the size of each effect was **not measured**.
- The seller-or-carrier rule is one of several possible rules and may lean toward "carrier".
- Results depend on the whole-day delay rule.
- Many lanes, sellers and categories have few orders, and many tie at 100% on time.
- Excluded orders (multi-seller, multi-category, negative timings) are not represented in some tables.
- The first months of 2016 hold only a handful of orders.
- Review-score gaps are averages, not proof of cause and effect.
- The data licence and version are unverified.


## Author and contact
I'm Mina Khella, a BSc student of statistics and economics at "Università degli studi di Milano-Bicocca". 
e-mail - mina.khellas@gmail.com
LinkedIn - https://www.linkedin.com/in/mina-khella-812113182
GitHub - github.com/jsKhella


