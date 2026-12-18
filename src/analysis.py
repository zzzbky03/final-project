import json
import warnings

import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")

DATA_FILE = "data/pet_imports.csv"
YEARS = list(range(2013, 2025))
CHINA = "5700"
FOOD = "230910"
LEASH = "4201003000"
THRESHOLD = 0.20
FE = "C(unit) + C(product_year, Treatment('base'))"


def load_panel(path=DATA_FILE):
    raw = pd.read_csv(path, dtype={"CTY_CODE": str, "product": str})
    raw["value"] = pd.to_numeric(raw["GEN_VAL_YR"])
    is_country = raw["CTY_CODE"].str.isdigit() & (raw["CTY_CODE"].str[0] != "0")
    countries = raw[is_country & (raw["value"] > 0)].copy()
    countries["unit"] = countries["product"] + "_" + countries["CTY_CODE"]
    years_per_unit = countries.groupby("unit")["year"].nunique()
    keep = years_per_unit[years_per_unit == len(YEARS)].index
    panel = countries[countries["unit"].isin(keep)].copy()
    panel["china"] = (panel["CTY_CODE"] == CHINA).astype(int)
    panel["log_value"] = np.log(panel["value"])
    return panel


def make_did_data(panel):
    did_data = panel[panel["year"] != 2018].copy()
    did_data["post"] = (did_data["year"] >= 2019).astype(int)
    did_data["treated_post"] = did_data["china"] * did_data["post"]
    did_data["product_year"] = did_data["product"] + "_" + did_data["year"].astype(str)
    did_data.loc[did_data["year"] == 2013, "product_year"] = "base"
    return did_data


def run_did(data, treat_col):
    fit = smf.ols("log_value ~ " + treat_col + " + " + FE, data=data).fit()
    return fit.params[treat_col]


def permutation(did_data, est):
    others = did_data[did_data["china"] == 0].copy()
    food_units = others[others["product"] == FOOD]["unit"].unique()
    leash_units = others[others["product"] == LEASH]["unit"].unique()
    placebo = []
    for a in food_units:
        for b in leash_units:
            fake_unit = others["unit"].isin([a, b]).astype(int)
            others["fake"] = fake_unit * others["post"]
            placebo.append(run_did(others, "fake"))
    se = np.std(placebo)
    count = 0
    for b in placebo:
        if abs(b) >= abs(est):
            count = count + 1
    p_value = count / len(placebo)
    return se, p_value


def robustness_value(t_stat, dof):
    f = abs(t_stat) / np.sqrt(dof)
    return 0.5 * (np.sqrt(f**4 + 4 * f**2) - f**2)


def main(data_path=DATA_FILE, out_path="results.json"):
    panel = load_panel(data_path)
    did_data = make_did_data(panel)

    fit = smf.ols("log_value ~ treated_post + " + FE, data=did_data).fit()
    est = fit.params["treated_post"]
    se, p_value = permutation(did_data, est)
    rv = robustness_value(est / se, fit.df_resid)

    china_2017 = panel[(panel["china"] == 1) & (panel["year"] == 2017)]["value"].sum() / 1000000

    results = {
        "question": "Did the 2018 US tariff cut US imports of pet food and dog leashes from China?",
        "design": "DiD", "estimand": "effect on the treated (China)",
        "estimate": float(est), "se": float(se), "n": int(len(did_data)),
        "unit": "log points of US imports from China",
        "baseline": float(china_2017),
        "threshold": float(np.log(1 - THRESHOLD)),
        "robustness_value": float(rv),
        "p_value": float(p_value),
    }
    with open(out_path, "w") as f:
        json.dump(results, f, indent=1)

    print("estimate:", round(est, 3), "SE:", round(se, 3), "p-value:", round(p_value, 3),
          "N:", len(did_data))
    print("95% CI:", round(est - 1.96 * se, 3), "to", round(est + 1.96 * se, 3))
    print("robustness value:", round(100 * rv, 1), "%")
    print("wrote", out_path)


if __name__ == "__main__":
    main()
