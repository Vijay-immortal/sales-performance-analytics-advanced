# Sales Performance Analysis — Advanced (Superstore identity)

**Original:** [Sales-Analysis-Dashboard-Power-BI-Tableau-](https://github.com/Vijay-immortal/Sales-Analysis-Dashboard-Power-BI-Tableau-) (Power BI Superstore dashboard, RLS, tooltips).
**This version** adds the analytical layer behind the dashboard: DuckDB SQL KPI layer, discount–margin economics, and a forecast with honest holdout error. Same business questions, reproducible code instead of only a .pbix.

> ⚠️ Data is **seeded synthetic** Superstore-style order lines (120,000 lines, 2022–2025) from `src/run.py`.

## Results (computed, synthetic data)
- Sales 147,993,621 · profit 18,346,048 · margin 12.40% · avg discount 17.5%.
- Regions: West largest sales (46.48M); margins tight 12.3–12.5% across regions — region is a volume story, not a margin story.
- **Discount is the margin killer:** 1–10% band margin 17.89% (0.1% loss lines) → 21–35% margin 7.07% (9.0% loss lines) → 36%+ margin **−0.61%** (39.4% of lines lose money).
- Forecast (trend + seasonal blend, 6-month holdout): MAPE **3.04%** vs seasonal-naive 4.32%.

## Architecture
`src/run.py` generates data → DuckDB SQL (`outputs/kpi.csv`, `by_region.csv`, `by_category.csv`, `monthly.csv`, `discount_bands.csv`) → charts + `outputs/summary.json`. These CSV/JSON outputs are exactly what a Power BI/Tableau layer or web dashboard should consume.
## Run
```bash
pip install -r requirements.txt && python src/run.py && python -m pytest tests -q
```
## Limitations
Synthetic demand has no promotions calendar/stockouts; discount effect is built into the generator, so the finding validates the method, not a real pricing claim. On real data: add price elasticity by sub-category and returns.
## Recruiter talking points
SQL KPI layer design; loss-line rate as a KPI; holdout MAPE vs naive baseline; discount guardrail recommendation (>35% needs approval).
