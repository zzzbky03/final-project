# Did the 2018 US tariff push pet-product buyers away from China?

I use difference-in-differences to see if the 2018 US tariff (Section 301, List 3) cut US imports of pet food and dog leashes from China, compared with the same products from 56 other countries, 2013 to 2024.

**Video:** https://drive.google.com/file/d/1iK4wG9qc9JhhSYO8oe1H8GHSPW11yDnZ/view?usp=sharing

**Dashboard:** https://final-project-nk65zcgmn7vejgfqd2hvye.streamlit.app/

## Question and decision

- **Client:** a Chinese factory that makes pet products for US buyers.
- **Decision:** move part of production to Vietnam, or stay in China.
- **Rule (set before the analysis):** move if the tariff cut imports from China by 20% or more.

## Main result

- The tariff cut US imports from China by about 59% (-0.887 log points), 95% CI -2.63 to 0.86, permutation p-value 0.31, N = 638.
- This is not robust. A placebo date in 2016 gives -0.27, and adding a trend for each unit gives 0.21. China was already falling behind before the tariff.
- I read -0.887 as an upper bound. Advice: move one leash line first and keep the China line. Don't move pet food yet.

## Files

| File | What it is |
|---|---|
| `final_project.ipynb` | Full analysis. Every number in the report is printed here. |
| `src/analysis.py` | Module: loads the data, runs the DiD and the permutation test, writes `results.json`. |
| `results.json` | The numbers the dashboard uses. |
| `app.py` | Streamlit dashboard. It only reads `results.json`, it does not fit a model. |
| `data/pet_imports.csv` | US imports by product, country and year. |
| `requirements.txt` | Packages needed. |

## How to reproduce

```bash
pip install -r requirements.txt
python src/analysis.py
streamlit run app.py
```


## Data

US Census Bureau, International Trade data: https://www.census.gov/data/developers/data-sets/international-trade.html (public domain).
