#!/usr/bin/env python3
"""
Beløbsreformen 2023: Eksport af data til React-dashboard
=========================================================
Genbruger data-cleaning og analyse-logikken fra beloebsreform_analyse.py,
men eksporterer resultaterne som JSON-filer, der kan konsumeres direkte
af et React/Recharts dashboard.

Output (i ./dashboard_data/):
    tidsserie.json           — månedlige serier: behandling, kontrol, positivlister
    sammensaetning.json      — 4 underkategorier i behandlingsgruppen
    did_indeks.json          — begge serier normaliseret til marts 2023 = 100
    regression_results.json  — ITS og DiD koefficienter med SE og p-værdier
    nogletal.json            — sammenfattende KPI'er til hero-kort

Brug:
    cd "/sti/til/Policy Evaluation Dashboard"
    python export_dashboard_data.py

Scriptet leder efter en fil ved navn `export_*.json` i samme mappe som
scriptet selv — læg Jobindsats-eksporten i mappen og kør.
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

# ============================================================
# 0. Konfiguration
# ============================================================
SCRIPT_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = SCRIPT_DIR / "dashboard_data"
OUTPUT_DIR.mkdir(exist_ok=True)

MONTH_MAP = {
    "Jan": 1, "Feb": 2, "Mar": 3, "Apr": 4, "Maj": 5, "Jun": 6,
    "Jul": 7, "Aug": 8, "Sep": 9, "Okt": 10, "Nov": 11, "Dec": 12,
}
REFORM_DATE = pd.Timestamp("2023-04-01")
NORM_DATE = pd.Timestamp("2023-03-01")

BEHANDLING_CATS = [
    "Beløbsordningen",
    "Supplerende beløbsordning",
    "Fast track - Beløbssporet",
    "Fast track - Supplerende beløbsspor",
]
KONTROL_CATS = ["Lønarb. og selvst. erhv. (EU-opholdsbek.)"]
POSITIV_CATS = ["Positivlisten for højtuddannede", "Positivlisten for faglærte"]

# Slugs til React — undgår mellemrum, bindestreger, æøå i JSON-keys
CAT_SLUGS = {
    "Beløbsordningen": "beloebsordningen",
    "Supplerende beløbsordning": "supplerende",
    "Fast track - Beløbssporet": "fasttrack_beloeb",
    "Fast track - Supplerende beløbsspor": "fasttrack_suppl",
}


def find_source_json() -> Path:
    """Find Jobindsats-eksporten i samme mappe som scriptet.

    Leder efter en fil, der matcher `export_*.json` (ikke vores egne
    outputs i dashboard_data/). Hvis der er flere, vælges den med
    længst filnavn (typisk den mest specifikke export).
    """
    candidates = [
        p for p in SCRIPT_DIR.glob("export_*.json")
        if p.parent == SCRIPT_DIR  # ekskluder dashboard_data/
    ]
    if not candidates:
        sys.exit(
            f"FEJL: Fandt ingen 'export_*.json' i {SCRIPT_DIR}.\n"
            f"Læg Jobindsats-eksporten i mappen og kør scriptet igen."
        )
    # Vælg den med længst filnavn (mest specifik), og flag hvis flere
    if len(candidates) > 1:
        print(f"Advarsel: Fandt {len(candidates)} export-filer, vælger:")
        for c in candidates:
            print(f"  - {c.name}")
    return max(candidates, key=lambda p: len(p.name))


# ============================================================
# 1. Data cleaning (identisk logik som hovedanalysen)
# ============================================================
def load_and_clean(path: Path) -> pd.DataFrame:
    with open(path, "r", encoding="utf-8") as f:
        raw = json.load(f)

    cols = [
        "periode", "geografi", "bopaelsland", "opholdsgr_1", "opholdsgr_2",
        "opholdsgr_3", "statsborger_1", "statsborger_2", "branche",
        "vaerdi", "maaleenhed",
    ]
    df = pd.DataFrame(raw, columns=cols)

    def parse_danish_date(s):
        parts = s.strip().split()
        if len(parts) != 2:
            return pd.NaT
        m = MONTH_MAP.get(parts[0])
        if m is None:
            return pd.NaT
        return pd.Timestamp(year=int(parts[1]), month=m, day=1)

    def parse_danish_number(s):
        s = str(s).strip()
        if s in (".", "", "nan"):
            return np.nan
        try:
            return float(s.replace(".", ""))
        except ValueError:
            return np.nan

    df["dato"] = df["periode"].apply(parse_danish_date)
    df["antal"] = df["vaerdi"].apply(parse_danish_number)
    df = df.dropna(subset=["dato"])
    df = df[df["maaleenhed"] == "Antal beskæftigede udenlandske statsborgere"]

    # Håndter bopæl-dimensionens duplikater: behold totalrækken
    if (df["bopaelsland"] == "Bopælsland i alt").any():
        df = df[df["bopaelsland"] == "Bopælsland i alt"].copy()
    else:
        df = (
            df.sort_values("antal", ascending=False)
            .drop_duplicates(subset=["dato", "opholdsgr_3"], keep="first")
            .copy()
        )
    return df


def build_groups(df: pd.DataFrame):
    df_beh = (
        df[df["opholdsgr_3"].isin(BEHANDLING_CATS)]
        .groupby("dato")["antal"].sum().reset_index()
        .rename(columns={"antal": "behandling"})
    )
    df_kon = (
        df[df["opholdsgr_3"].isin(KONTROL_CATS)]
        .groupby("dato")["antal"].sum().reset_index()
        .rename(columns={"antal": "kontrol"})
    )
    df_pos = (
        df[df["opholdsgr_3"].isin(POSITIV_CATS)]
        .groupby("dato")["antal"].sum().reset_index()
        .rename(columns={"antal": "positivlister"})
    )
    df_detail = (
        df[df["opholdsgr_3"].isin(BEHANDLING_CATS)]
        .pivot_table(
            index="dato", columns="opholdsgr_3",
            values="antal", aggfunc="sum",
        )
        .fillna(0).reset_index()
    )
    df_all = (
        df_beh.merge(df_kon, on="dato", how="outer")
        .merge(df_pos, on="dato", how="outer")
        .sort_values("dato").reset_index(drop=True)
    )
    return df_all, df_detail


# ============================================================
# 2. Regressioner
# ============================================================
def run_its(df_all: pd.DataFrame):
    df_its = df_all[
        (df_all["dato"] >= "2019-01-01") & (df_all["dato"] <= "2025-12-31")
    ].copy()
    df_its = df_its.sort_values("dato").reset_index(drop=True)
    df_its["tid"] = np.arange(1, len(df_its) + 1)
    df_its["post_reform"] = (df_its["dato"] >= REFORM_DATE).astype(int)
    post_mask = df_its["dato"] >= REFORM_DATE
    df_its["tid_efter_reform"] = 0
    df_its.loc[post_mask, "tid_efter_reform"] = np.arange(1, post_mask.sum() + 1)

    X = sm.add_constant(df_its[["tid", "post_reform", "tid_efter_reform"]])
    y = df_its["behandling"]
    mask = y.notna() & X.notna().all(axis=1)
    return sm.OLS(y[mask], X[mask]).fit(cov_type="HC1")


def run_did(df_all: pd.DataFrame):
    df = df_all[
        (df_all["dato"] >= "2019-01-01") & (df_all["dato"] <= "2025-12-31")
    ].sort_values("dato").copy()
    norm_b = df.loc[df["dato"] == NORM_DATE, "behandling"].values[0]
    norm_k = df.loc[df["dato"] == NORM_DATE, "kontrol"].values[0]

    pb = df[["dato", "behandling"]].assign(
        y=lambda d: d["behandling"] / norm_b * 100, behandling_dummy=1
    )
    pk = df[["dato", "kontrol"]].assign(
        y=lambda d: d["kontrol"] / norm_k * 100, behandling_dummy=0
    )
    panel = pd.concat(
        [
            pb[["dato", "y", "behandling_dummy"]],
            pk[["dato", "y", "behandling_dummy"]],
        ],
        ignore_index=True,
    )
    panel["post"] = (panel["dato"] >= REFORM_DATE).astype(int)
    panel["did"] = panel["behandling_dummy"] * panel["post"]
    panel = panel.dropna(subset=["y"])

    X = sm.add_constant(panel[["behandling_dummy", "post", "did"]])
    return sm.OLS(panel["y"], X).fit(cov_type="HC1"), norm_b, norm_k


def significance_stars(p):
    if p < 0.001:
        return "***"
    if p < 0.01:
        return "**"
    if p < 0.05:
        return "*"
    return ""


# ============================================================
# 3. Eksport-funktioner
# ============================================================
def export_tidsserie(df_all: pd.DataFrame):
    df = df_all[df_all["dato"] >= "2019-01-01"].copy()
    records = []
    for _, row in df.iterrows():
        records.append({
            "dato": row["dato"].strftime("%Y-%m-%d"),
            "behandling": None if pd.isna(row["behandling"]) else int(row["behandling"]),
            "kontrol": None if pd.isna(row["kontrol"]) else int(row["kontrol"]),
            "positivlister": None if pd.isna(row["positivlister"]) else int(row["positivlister"]),
        })
    out = OUTPUT_DIR / "tidsserie.json"
    out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  → {out.name}  ({len(records)} rækker)")


def export_sammensaetning(df_detail: pd.DataFrame):
    df = df_detail[df_detail["dato"] >= "2019-01-01"].copy()
    records = []
    for _, row in df.iterrows():
        rec = {"dato": row["dato"].strftime("%Y-%m-%d")}
        for cat, slug in CAT_SLUGS.items():
            val = row.get(cat, 0)
            rec[slug] = 0 if pd.isna(val) else int(val)
        records.append(rec)
    out = OUTPUT_DIR / "sammensaetning.json"
    out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  → {out.name}  ({len(records)} rækker)")


def export_did_indeks(df_all: pd.DataFrame, norm_b: float, norm_k: float):
    df = df_all[df_all["dato"] >= "2019-01-01"].copy()
    records = []
    for _, row in df.iterrows():
        beh_idx = row["behandling"] / norm_b * 100 if pd.notna(row["behandling"]) else None
        kon_idx = row["kontrol"] / norm_k * 100 if pd.notna(row["kontrol"]) else None
        records.append({
            "dato": row["dato"].strftime("%Y-%m-%d"),
            "behandling_idx": None if beh_idx is None else round(beh_idx, 2),
            "kontrol_idx": None if kon_idx is None else round(kon_idx, 2),
        })
    out = OUTPUT_DIR / "did_indeks.json"
    out.write_text(json.dumps(records, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  → {out.name}  ({len(records)} rækker)")


def export_regression_results(its_model, did_model):
    its_labels = {
        "const": "Intercept (β₀)",
        "tid": "Trend pr. måned (β₁)",
        "post_reform": "Niveauspring v. reform (β₂)",
        "tid_efter_reform": "Trend-ændring efter reform (β₃)",
    }
    did_labels = {
        "const": "Intercept (α)",
        "behandling_dummy": "Behandlingsgruppe (β₁)",
        "post": "Post-reform (β₂)",
        "did": "DiD-estimat (β₃)",
    }

    def pack(model, labels):
        params = []
        for name, label in labels.items():
            p = float(model.pvalues[name])
            params.append({
                "name": name,
                "label": label,
                "coef": round(float(model.params[name]), 3),
                "se": round(float(model.bse[name]), 3),
                "t": round(float(model.tvalues[name]), 3),
                "p": p,
                "significance": significance_stars(p),
            })
        return {
            "n_obs": int(model.nobs),
            "r_squared": round(float(model.rsquared), 4),
            "adj_r_squared": round(float(model.rsquared_adj), 4),
            "parameters": params,
        }

    payload = {
        "its": pack(its_model, its_labels),
        "did": pack(did_model, did_labels),
    }
    out = OUTPUT_DIR / "regression_results.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  → {out.name}")


def export_nogletal(df, df_all, its_model, did_model):
    pre_mask = (df_all["dato"] >= "2022-04-01") & (df_all["dato"] < "2023-04-01")
    post_mask = (df_all["dato"] >= "2023-04-01") & (df_all["dato"] <= "2024-03-01")
    pre_avg = float(df_all.loc[pre_mask, "behandling"].mean())
    post_avg = float(df_all.loc[post_mask, "behandling"].mean())
    latest = df_all.sort_values("dato").iloc[-1]

    df_beloeb = (
        df[df["opholdsgr_3"] == "Beløbsordningen"]
        .groupby("dato")["antal"].sum().reset_index()
        .sort_values("dato")
    )
    b_pre = float(
        df_beloeb.loc[
            (df_beloeb["dato"] >= "2022-04-01") & (df_beloeb["dato"] < "2023-04-01"),
            "antal",
        ].mean()
    )
    b_post = float(
        df_beloeb.loc[
            (df_beloeb["dato"] >= "2023-04-01") & (df_beloeb["dato"] <= "2024-03-01"),
            "antal",
        ].mean()
    )

    df_suppl = (
        df[df["opholdsgr_3"] == "Supplerende beløbsordning"]
        .groupby("dato")["antal"].sum().reset_index()
        .sort_values("dato")
    )
    df_suppl = df_suppl[df_suppl["antal"] > 0]
    suppl_latest = int(df_suppl.iloc[-1]["antal"]) if len(df_suppl) else 0
    suppl_start_dato = (
        df_suppl.iloc[0]["dato"].strftime("%Y-%m-%d") if len(df_suppl) else None
    )

    payload = {
        "reform_dato": REFORM_DATE.strftime("%Y-%m-%d"),
        "seneste_maaned": latest["dato"].strftime("%Y-%m-%d"),
        "behandlingsgruppe": {
            "pre_reform_avg_12m": round(pre_avg),
            "post_reform_avg_12m": round(post_avg),
            "aendring_absolut": round(post_avg - pre_avg),
            "aendring_pct": round((post_avg / pre_avg - 1) * 100, 1),
            "seneste_vaerdi": int(latest["behandling"]),
        },
        "gamle_beloebsordning": {
            "pre_reform_avg_12m": round(b_pre),
            "post_reform_avg_12m": round(b_post),
            "aendring_pct": round((b_post / b_pre - 1) * 100, 1),
            "substitution_note": (
                "Begrænset substitution — den nye ordning tiltrækker primært ny arbejdskraft"
                if b_post >= b_pre * 0.9
                else "Betydelig substitution fra gammel til ny ordning"
            ),
        },
        "supplerende_ordning": {
            "start_dato": suppl_start_dato,
            "seneste_vaerdi": suppl_latest,
            "note": "Ordningen eksisterede ikke før reformen — ren netto-effekt",
        },
        "its": {
            "niveauspring": round(float(its_model.params["post_reform"])),
            "niveauspring_p": float(its_model.pvalues["post_reform"]),
            "trend_aendring": round(float(its_model.params["tid_efter_reform"])),
            "trend_aendring_p": float(its_model.pvalues["tid_efter_reform"]),
            "trend_pre": round(float(its_model.params["tid"])),
            "r_squared": round(float(its_model.rsquared), 4),
        },
        "did": {
            "estimat_indekspoint": round(float(did_model.params["did"]), 2),
            "se": round(float(did_model.bse["did"]), 2),
            "p_vaerdi": float(did_model.pvalues["did"]),
            "fortolkning": (
                "Behandlingsgruppen voksede {:.1f} procentpoint mere end kontrolgruppen "
                "efter reformen, relativt til marts 2023-niveauet".format(
                    float(did_model.params["did"])
                )
            ),
        },
    }
    out = OUTPUT_DIR / "nogletal.json"
    out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"  → {out.name}")


# ============================================================
# 4. Main
# ============================================================
def main():
    source = find_source_json()
    print(f"Kilde: {source.name}")

    print("\nIndlæser og renser data…")
    df = load_and_clean(source)
    df_all, df_detail = build_groups(df)
    print(
        f"  Perioder: {len(df_all)}  "
        f"({df_all['dato'].min():%b %Y} – {df_all['dato'].max():%b %Y})"
    )

    print("\nKører regressioner…")
    its_model = run_its(df_all)
    did_model, norm_b, norm_k = run_did(df_all)
    print(
        f"  ITS   R² = {its_model.rsquared:.4f}  "
        f"β₂ = {its_model.params['post_reform']:+,.0f}"
    )
    print(
        f"  DiD   R² = {did_model.rsquared:.4f}  "
        f"β₃ = {did_model.params['did']:+.2f}"
    )

    print(f"\nEksporterer JSON til {OUTPUT_DIR.name}/…")
    export_tidsserie(df_all)
    export_sammensaetning(df_detail)
    export_did_indeks(df_all, norm_b, norm_k)
    export_regression_results(its_model, did_model)
    export_nogletal(df, df_all, its_model, did_model)

    print("\nFærdig. Alle filer klar til React-dashboardet.")


if __name__ == "__main__":
    main()
