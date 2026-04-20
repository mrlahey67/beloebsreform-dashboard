#!/usr/bin/env python3
"""
Beløbsreformen 2023: Policy Evaluering
=======================================
Analyse af effekten af beløbsreformen pr. 1. april 2023 på udenlandsk arbejdskraft i Danmark.
- Beløbsgrænsen sænket fra 465.000 kr til 375.000 kr
- Formodningsreglen afskaffet
- Supplerende beløbsordning (375.000 kr) oprettet

Data: Jobindsats.dk, månedlige tal jan 2017 – jan 2026
"""

import json
import warnings
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.ticker as mticker
import matplotlib.dates as mdates
from datetime import datetime
import statsmodels.api as sm
from statsmodels.stats.diagnostic import het_breuschpagan

warnings.filterwarnings('ignore')

# ============================================================
# 0. Konfiguration
# ============================================================
DATA_PATH = "mnt/uploads/export_Udenlandsk arbejdskraft_ Udenlandske statsborgere med lønindkomst i Danmark (Opholdsgrundlag, statsborgerskab, branche)-2-kopi.json"
OUTPUT_DIR = "mnt/Policy Evaluation Dashboard/"

COLORS = {
    'behandling': '#1b4f72',
    'kontrol': '#e67e22',
    'positivlister': '#27ae60',
    'reform': '#c0392b',
    'beloeb': '#2980b9',
    'suppl': '#8e44ad',
    'fasttrack_beloeb': '#16a085',
    'fasttrack_suppl': '#d35400',
}

# Danske månedsnavne til parsing
MONTH_MAP = {
    'Jan': 1, 'Feb': 2, 'Mar': 3, 'Apr': 4, 'Maj': 5, 'Jun': 6,
    'Jul': 7, 'Aug': 8, 'Sep': 9, 'Okt': 10, 'Nov': 11, 'Dec': 12
}

REFORM_DATE = pd.Timestamp('2023-04-01')
NORM_DATE = pd.Timestamp('2023-03-01')  # Sidste præ-reform måned

# ============================================================
# 1. Data cleaning
# ============================================================
print("=" * 70)
print("BELØBSREFORMEN 2023: POLICY EVALUERING")
print("=" * 70)
print("\n1. DATA CLEANING")
print("-" * 40)

with open(DATA_PATH, 'r', encoding='utf-8') as f:
    raw = json.load(f)

print(f"   Rå data: {len(raw)} rækker")

# Opret DataFrame
cols = ['periode', 'geografi', 'bopaelsland', 'opholdsgr_1', 'opholdsgr_2',
        'opholdsgr_3', 'statsborger_1', 'statsborger_2', 'branche', 'vaerdi', 'maaleenhed']
df = pd.DataFrame(raw, columns=cols)

# Parse danske datoer
def parse_danish_date(s):
    parts = s.strip().split()
    if len(parts) != 2:
        return pd.NaT
    month_str, year_str = parts
    month = MONTH_MAP.get(month_str)
    if month is None:
        return pd.NaT
    return pd.Timestamp(year=int(year_str), month=month, day=1)

df['dato'] = df['periode'].apply(parse_danish_date)
df = df.dropna(subset=['dato'])

# Konverter værdier — dansk tusindseparator (punktum), manglende = "."
def parse_danish_number(s):
    s = str(s).strip()
    if s == '.' or s == '' or s.lower() == 'nan':
        return np.nan
    # Fjern punktum (tusindseparator) og konverter
    s = s.replace('.', '')
    try:
        return float(s)
    except ValueError:
        return np.nan

df['antal'] = df['vaerdi'].apply(parse_danish_number)

# Filtrer til kun "Antal beskæftigede udenlandske statsborgere"
df = df[df['maaleenhed'] == 'Antal beskæftigede udenlandske statsborgere'].copy()
print(f"   Efter filtrering til beskæftigede: {len(df)} rækker")

# Håndtér duplikerede rækker — behold totalrækken (Bopælsland i alt) per periode/kategori
# Hvis "Bopælsland i alt" findes, brug den; ellers brug max-værdien
# Check hvad der giver totalen
has_total = df[df['bopaelsland'] == 'Bopælsland i alt']
if len(has_total) > 0:
    df = df[df['bopaelsland'] == 'Bopælsland i alt'].copy()
    print(f"   Filtreret til 'Bopælsland i alt': {len(df)} rækker")
else:
    # Behold max-værdien per periode/kategori
    df = df.sort_values('antal', ascending=False).drop_duplicates(
        subset=['dato', 'opholdsgr_3'], keep='first').copy()
    print(f"   Beholdt max-værdi per periode/kategori: {len(df)} rækker")

# Relevante kategorier i kolonne 5 (opholdsgr_3)
detail_cats = df['opholdsgr_3'].unique()
print(f"   Unikke kategorier (kol. 5): {sorted(detail_cats)}")

# Post-reform dummy
df['post_reform'] = (df['dato'] >= REFORM_DATE).astype(int)

# ============================================================
# 2. Konstruér analytiske grupper
# ============================================================
print("\n2. ANALYTISKE GRUPPER")
print("-" * 40)

# Behandlingsgruppe: Beløbsordninger for 3. lande
behandling_cats = [
    'Beløbsordningen',
    'Supplerende beløbsordning',
    'Fast track - Beløbssporet',
    'Fast track - Supplerende beløbsspor'
]

# Kontrolgruppe: EU-opholdsbek.
kontrol_cats = ['Lønarb. og selvst. erhv. (EU-opholdsbek.)']

# Positivlister
positiv_cats = ['Positivlisten for højtuddannede', 'Positivlisten for faglærte']

# Aggreger behandlingsgruppen
df_behandling = df[df['opholdsgr_3'].isin(behandling_cats)].groupby('dato')['antal'].sum().reset_index()
df_behandling.columns = ['dato', 'behandling']

# Kontrolgruppe
df_kontrol = df[df['opholdsgr_3'].isin(kontrol_cats)].groupby('dato')['antal'].sum().reset_index()
df_kontrol.columns = ['dato', 'kontrol']

# Positivlister
df_positiv = df[df['opholdsgr_3'].isin(positiv_cats)].groupby('dato')['antal'].sum().reset_index()
df_positiv.columns = ['dato', 'positivlister']

# Detaljer for behandlingsgruppen
df_detail = df[df['opholdsgr_3'].isin(behandling_cats)].pivot_table(
    index='dato', columns='opholdsgr_3', values='antal', aggfunc='sum'
).fillna(0).reset_index()

# Samlet datasæt
df_all = df_behandling.merge(df_kontrol, on='dato', how='outer').merge(df_positiv, on='dato', how='outer')
df_all = df_all.sort_values('dato').reset_index(drop=True)

print(f"   Behandlingsgruppe (erhvervsordninger 3. lande): {len(behandling_cats)} kategorier")
print(f"   Kontrolgruppe (EU-opholdsbek.): {len(kontrol_cats)} kategori")
print(f"   Positivlister: {len(positiv_cats)} kategorier")
print(f"   Perioder i samlet datasæt: {len(df_all)}")
print(f"   Tidsinterval: {df_all['dato'].min().strftime('%b %Y')} – {df_all['dato'].max().strftime('%b %Y')}")

# ============================================================
# 3. Deskriptiv analyse — Plots
# ============================================================
print("\n3. DESKRIPTIV ANALYSE")
print("-" * 40)

# Matplotlib opsætning
plt.rcParams.update({
    'figure.dpi': 150,
    'font.size': 11,
    'axes.titlesize': 14,
    'axes.titleweight': 'bold',
    'axes.labelsize': 11,
    'xtick.labelsize': 9,
    'ytick.labelsize': 10,
    'legend.fontsize': 10,
    'font.family': 'sans-serif',
})

def add_reform_line(ax, ymin=None, ymax=None):
    """Tilføj reformlinje til plot."""
    if ymin is None:
        ymin = ax.get_ylim()[0]
    if ymax is None:
        ymax = ax.get_ylim()[1]
    ax.axvline(REFORM_DATE, color=COLORS['reform'], linestyle='--', linewidth=1.5, alpha=0.8)
    ax.text(REFORM_DATE + pd.Timedelta(days=15), ymax * 0.97, 'Beløbsreform\n1. april 2023',
            color=COLORS['reform'], fontsize=9, va='top', ha='left', fontweight='bold')

def format_thousands(x, p):
    return f'{x:,.0f}'.replace(',', '.')

# --- PLOT 1: Tidsserie-overblik ---
print("   Genererer Plot 1: Tidsserie-overblik...")
df_plot1 = df_all[df_all['dato'] >= '2019-01-01'].copy()

fig, ax = plt.subplots(figsize=(12, 6.67))
ax.plot(df_plot1['dato'], df_plot1['behandling'], color=COLORS['behandling'],
        linewidth=2.2, label='Erhvervsordninger, 3. lande', zorder=3)
ax.plot(df_plot1['dato'], df_plot1['kontrol'], color=COLORS['kontrol'],
        linewidth=2.2, label='EU-opholdsbek. (kontrol)', zorder=3)
ax.plot(df_plot1['dato'], df_plot1['positivlister'], color=COLORS['positivlister'],
        linewidth=2.2, label='Positivlister', zorder=3)

add_reform_line(ax)
ax.set_title('Udenlandsk arbejdskraft i Danmark efter opholdsgrundlag, 2019–2026')
ax.set_ylabel('Antal beskæftigede')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_thousands))
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=False, edgecolor='gray')
ax.set_xlim(pd.Timestamp('2019-01-01'), df_plot1['dato'].max() + pd.Timedelta(days=30))
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'tidsserie_overblik.png', dpi=150, bbox_inches='tight')
plt.close()
print("   → Gemt: tidsserie_overblik.png")

# --- PLOT 2: Behandlingsgruppe detaljer (stacked area) ---
print("   Genererer Plot 2: Behandlingsgruppe detaljer...")
df_detail_sorted = df_detail.sort_values('dato')
df_detail_plot = df_detail_sorted[df_detail_sorted['dato'] >= '2019-01-01'].copy()

# Definer rækkefølge og farver for stacking
stack_order = ['Beløbsordningen', 'Supplerende beløbsordning',
               'Fast track - Beløbssporet', 'Fast track - Supplerende beløbsspor']
stack_colors = [COLORS['beloeb'], COLORS['suppl'], COLORS['fasttrack_beloeb'], COLORS['fasttrack_suppl']]

# Sørg for alle kolonner eksisterer
for col in stack_order:
    if col not in df_detail_plot.columns:
        df_detail_plot[col] = 0

fig, ax = plt.subplots(figsize=(12, 6.67))
stack_data = [df_detail_plot[cat].values for cat in stack_order]
ax.stackplot(df_detail_plot['dato'], *stack_data, labels=stack_order, colors=stack_colors, alpha=0.85)

add_reform_line(ax)
ax.set_title('Erhvervsordninger for 3. lande: Sammensætning over tid')
ax.set_ylabel('Antal beskæftigede')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_thousands))
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=False, edgecolor='gray')
ax.set_xlim(pd.Timestamp('2019-01-01'), df_detail_plot['dato'].max() + pd.Timedelta(days=30))
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'behandlingsgruppe_detaljer.png', dpi=150, bbox_inches='tight')
plt.close()
print("   → Gemt: behandlingsgruppe_detaljer.png")

# --- PLOT 3: Diff-in-diff visualisering ---
print("   Genererer Plot 3: Diff-in-diff visualisering...")
df_did = df_all[df_all['dato'] >= '2019-01-01'].copy()

# Normalisér til indeks 100 i marts 2023
norm_beh = df_did.loc[df_did['dato'] == NORM_DATE, 'behandling'].values
norm_kon = df_did.loc[df_did['dato'] == NORM_DATE, 'kontrol'].values

if len(norm_beh) > 0 and len(norm_kon) > 0 and norm_beh[0] > 0 and norm_kon[0] > 0:
    df_did['behandling_idx'] = (df_did['behandling'] / norm_beh[0]) * 100
    df_did['kontrol_idx'] = (df_did['kontrol'] / norm_kon[0]) * 100
else:
    print("   ADVARSEL: Kunne ikke finde normaliseringsværdi for marts 2023")
    df_did['behandling_idx'] = df_did['behandling']
    df_did['kontrol_idx'] = df_did['kontrol']

fig, ax = plt.subplots(figsize=(12, 6.67))
ax.plot(df_did['dato'], df_did['behandling_idx'], color=COLORS['behandling'],
        linewidth=2.2, label='Erhvervsordninger, 3. lande (behandling)', zorder=3)
ax.plot(df_did['dato'], df_did['kontrol_idx'], color=COLORS['kontrol'],
        linewidth=2.2, label='EU-opholdsbek. (kontrol)', zorder=3)

# Shading af forskellen efter reformen
df_post = df_did[df_did['dato'] >= REFORM_DATE]
ax.fill_between(df_post['dato'], df_post['behandling_idx'], df_post['kontrol_idx'],
                alpha=0.15, color=COLORS['behandling'], label='DiD-forskel')

ax.axhline(100, color='gray', linestyle=':', linewidth=0.8, alpha=0.5)
add_reform_line(ax)
ax.set_title('Behandlings- vs. kontrolgruppe (indeks, marts 2023 = 100)')
ax.set_ylabel('Indeks (marts 2023 = 100)')
ax.xaxis.set_major_locator(mdates.YearLocator())
ax.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
ax.legend(loc='upper left', frameon=True, fancybox=True, shadow=False, edgecolor='gray')
ax.set_xlim(pd.Timestamp('2019-01-01'), df_did['dato'].max() + pd.Timedelta(days=30))
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'diff_in_diff_visual.png', dpi=150, bbox_inches='tight')
plt.close()
print("   → Gemt: diff_in_diff_visual.png")

# --- PLOT 4: Supplerende beløbsordning ---
print("   Genererer Plot 4: Supplerende beløbsordning...")
df_suppl = df[df['opholdsgr_3'] == 'Supplerende beløbsordning'].copy()
df_suppl = df_suppl.groupby('dato')['antal'].sum().reset_index()
df_suppl = df_suppl.sort_values('dato')
# Fra maj 2023 og fremad (ordningen eksisterede ikke før)
df_suppl = df_suppl[df_suppl['dato'] >= '2023-05-01'].copy()
df_suppl = df_suppl[df_suppl['antal'] > 0]

fig, ax = plt.subplots(figsize=(12, 6.67))
bars = ax.bar(df_suppl['dato'], df_suppl['antal'], width=25, color=COLORS['suppl'],
              alpha=0.85, edgecolor='white', linewidth=0.5)

# Tilføj værdilabels på hver 3. søjle
for i, (d, v) in enumerate(zip(df_suppl['dato'], df_suppl['antal'])):
    if i % 3 == 0 or i == len(df_suppl) - 1:
        ax.text(d, v + 30, f'{v:,.0f}'.replace(',', '.'), ha='center', va='bottom', fontsize=8)

ax.set_title('Supplerende beløbsordning: Månedlig udvikling siden oprettelse')
ax.set_ylabel('Antal beskæftigede')
ax.yaxis.set_major_formatter(mticker.FuncFormatter(format_thousands))
ax.xaxis.set_major_locator(mdates.MonthLocator(interval=3))
ax.xaxis.set_major_formatter(mdates.DateFormatter('%b %Y'))
plt.xticks(rotation=45)
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(OUTPUT_DIR + 'supplerende_vaekst.png', dpi=150, bbox_inches='tight')
plt.close()
print("   → Gemt: supplerende_vaekst.png")

# ============================================================
# 4. Interrupted Time Series (ITS) regression
# ============================================================
print("\n4. INTERRUPTED TIME SERIES (ITS) REGRESSION")
print("-" * 40)

df_its = df_all[(df_all['dato'] >= '2019-01-01') & (df_all['dato'] <= '2025-12-31')].copy()
df_its = df_its.sort_values('dato').reset_index(drop=True)
df_its['tid'] = np.arange(1, len(df_its) + 1)
df_its['post_reform'] = (df_its['dato'] >= REFORM_DATE).astype(int)

# tid_efter_reform: 0 før, 1, 2, 3... efter
reform_idx = df_its[df_its['dato'] >= REFORM_DATE].index
if len(reform_idx) > 0:
    first_reform = reform_idx[0]
    df_its['tid_efter_reform'] = 0
    df_its.loc[df_its['dato'] >= REFORM_DATE, 'tid_efter_reform'] = \
        np.arange(1, (df_its['dato'] >= REFORM_DATE).sum() + 1)
else:
    df_its['tid_efter_reform'] = 0

# OLS med robuste standardfejl (HC1)
X_its = df_its[['tid', 'post_reform', 'tid_efter_reform']].copy()
X_its = sm.add_constant(X_its)
y_its = df_its['behandling']

# Fjern NaN
mask = y_its.notna() & X_its.notna().all(axis=1)
X_its = X_its[mask]
y_its = y_its[mask]

model_its = sm.OLS(y_its, X_its).fit(cov_type='HC1')

print(f"\n   Model: Y_t = β₀ + β₁·tid + β₂·post_reform + β₃·tid_efter_reform")
print(f"   Observationer: {model_its.nobs:.0f}")
print(f"   R²: {model_its.rsquared:.4f}")
print(f"   Adj. R²: {model_its.rsquared_adj:.4f}")
print(f"\n   {'Parameter':<25} {'Koefficient':>12} {'Robust SE':>12} {'t-værdi':>10} {'p-værdi':>10}")
print(f"   {'-'*69}")
for param in ['const', 'tid', 'post_reform', 'tid_efter_reform']:
    coef = model_its.params[param]
    se = model_its.bse[param]
    t = model_its.tvalues[param]
    p = model_its.pvalues[param]
    stars = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
    label = {'const': 'β₀ (intercept)', 'tid': 'β₁ (trend)',
             'post_reform': 'β₂ (niveauspring)', 'tid_efter_reform': 'β₃ (trend-ændring)'}[param]
    print(f"   {label:<25} {coef:>12,.1f} {se:>12,.1f} {t:>10.3f} {p:>10.4f} {stars}")

print(f"\n   FORTOLKNING:")
print(f"   β₂ (niveauspring) = {model_its.params['post_reform']:,.0f}")
print(f"   → Ved reformens ikrafttræden ændrede antallet sig med ca. {model_its.params['post_reform']:,.0f} personer")
print(f"   β₃ (trend-ændring) = {model_its.params['tid_efter_reform']:,.0f}")
print(f"   → Efter reformen stiger/falder antallet med yderligere ca. {model_its.params['tid_efter_reform']:,.0f} pr. måned")

# ============================================================
# 5. Difference-in-Differences regression
# ============================================================
print("\n\n5. DIFFERENCE-IN-DIFFERENCES REGRESSION")
print("-" * 40)

# Forbered panel-data: behandling og kontrol som indekserede serier
df_did_reg = df_all[(df_all['dato'] >= '2019-01-01') & (df_all['dato'] <= '2025-12-31')].copy()
df_did_reg = df_did_reg.sort_values('dato')

# Normalisér til marts 2023 = 100
norm_b = df_did_reg.loc[df_did_reg['dato'] == NORM_DATE, 'behandling'].values[0]
norm_k = df_did_reg.loc[df_did_reg['dato'] == NORM_DATE, 'kontrol'].values[0]

# Panel-format: stack behandling og kontrol
panel_b = df_did_reg[['dato', 'behandling']].copy()
panel_b['y'] = (panel_b['behandling'] / norm_b) * 100
panel_b['behandling_dummy'] = 1
panel_b = panel_b[['dato', 'y', 'behandling_dummy']]

panel_k = df_did_reg[['dato', 'kontrol']].copy()
panel_k['y'] = (panel_k['kontrol'] / norm_k) * 100
panel_k['behandling_dummy'] = 0
panel_k = panel_k[['dato', 'y', 'behandling_dummy']]

panel = pd.concat([panel_b, panel_k], ignore_index=True)
panel['post'] = (panel['dato'] >= REFORM_DATE).astype(int)
panel['did'] = panel['behandling_dummy'] * panel['post']

# Fjern NaN
panel = panel.dropna(subset=['y'])

X_did = panel[['behandling_dummy', 'post', 'did']]
X_did = sm.add_constant(X_did)
y_did = panel['y']

model_did = sm.OLS(y_did, X_did).fit(cov_type='HC1')

print(f"\n   Model: Y_it = α + β₁·behandling_i + β₂·post_t + β₃·(behandling_i × post_t)")
print(f"   Serier normaliseret til indeks 100 i marts 2023")
print(f"   Observationer: {model_did.nobs:.0f}")
print(f"   R²: {model_did.rsquared:.4f}")
print(f"\n   {'Parameter':<30} {'Koefficient':>12} {'Robust SE':>12} {'t-værdi':>10} {'p-værdi':>10}")
print(f"   {'-'*74}")
for param in ['const', 'behandling_dummy', 'post', 'did']:
    coef = model_did.params[param]
    se = model_did.bse[param]
    t = model_did.tvalues[param]
    p = model_did.pvalues[param]
    stars = '***' if p < 0.001 else '**' if p < 0.01 else '*' if p < 0.05 else ''
    label = {'const': 'α (intercept)', 'behandling_dummy': 'β₁ (behandling)',
             'post': 'β₂ (post-reform)', 'did': 'β₃ (DiD-estimat)'}[param]
    print(f"   {label:<30} {coef:>12.2f} {se:>12.2f} {t:>10.3f} {p:>10.4f} {stars}")

print(f"\n   FORTOLKNING:")
print(f"   β₃ (DiD) = {model_did.params['did']:.2f} indekspoint")
if model_did.pvalues['did'] < 0.05:
    print(f"   → Statistisk signifikant (p = {model_did.pvalues['did']:.4f})")
    if model_did.params['did'] > 0:
        print(f"   → Behandlingsgruppen voksede {model_did.params['did']:.1f} indekspoint mere end kontrolgruppen")
    else:
        print(f"   → Behandlingsgruppen voksede {abs(model_did.params['did']):.1f} indekspoint mindre end kontrolgruppen")
else:
    print(f"   → Ikke statistisk signifikant (p = {model_did.pvalues['did']:.4f})")

# ============================================================
# 6. Sammenfatning
# ============================================================
print("\n\n" + "=" * 70)
print("SAMMENFATNING")
print("=" * 70)

# Beregn nøgletal
pre_reform_avg = df_all[(df_all['dato'] >= '2022-04-01') & (df_all['dato'] < '2023-04-01')]['behandling'].mean()
post_reform_avg = df_all[(df_all['dato'] >= '2023-04-01') & (df_all['dato'] <= '2024-03-01')]['behandling'].mean()
latest = df_all.sort_values('dato').iloc[-1]

# Supplerende beløbsordning
suppl_latest = df_suppl.sort_values('dato').iloc[-1]['antal'] if len(df_suppl) > 0 else 0

# Beløbsordningen alene
df_beloeb = df[df['opholdsgr_3'] == 'Beløbsordningen'].groupby('dato')['antal'].sum().reset_index()
df_beloeb = df_beloeb.sort_values('dato')
beloeb_pre = df_beloeb[(df_beloeb['dato'] >= '2022-04-01') & (df_beloeb['dato'] < '2023-04-01')]['antal'].mean()
beloeb_post = df_beloeb[(df_beloeb['dato'] >= '2023-04-01') & (df_beloeb['dato'] <= '2024-03-01')]['antal'].mean()

print(f"""
1. VÆKST I ERHVERVSORDNINGER EFTER REFORMEN
   Gennemsnit 12 mdr. før reformen:  {pre_reform_avg:>10,.0f} beskæftigede
   Gennemsnit 12 mdr. efter reformen: {post_reform_avg:>10,.0f} beskæftigede
   Ændring:                           {post_reform_avg - pre_reform_avg:>+10,.0f} ({((post_reform_avg/pre_reform_avg)-1)*100:+.1f}%)
   Seneste observation ({latest['dato'].strftime('%b %Y')}):    {latest['behandling']:>10,.0f} beskæftigede

2. ER VÆKSTEN DREVET AF DEN NYE SUPPLERENDE BELØBSORDNING?
   Supplerende beløbsordning seneste: {suppl_latest:>10,.0f} beskæftigede
   Den supplerende ordning er vokset fra 0 til {suppl_latest:,.0f} siden oprettelsen.
   Gamle beløbsordning, gns. før:     {beloeb_pre:>10,.0f}
   Gamle beløbsordning, gns. efter:   {beloeb_post:>10,.0f}
   Ændring i gamle ordning:           {beloeb_post - beloeb_pre:>+10,.0f} ({((beloeb_post/beloeb_pre)-1)*100:+.1f}%)

3. SUBSTITUTION MELLEM ORDNINGER?
   Hvis den gamle beløbsordning var faldet kraftigt, ville det tyde på substitution.
   Den gamle ordning ændrede sig med {((beloeb_post/beloeb_pre)-1)*100:+.1f}% i året efter reformen.
   {"→ Tyder på betydelig substitution fra gammel til ny ordning." if beloeb_post < beloeb_pre * 0.9 else "→ Begrænset substitution — begge ordninger vokser, reformen har tiltrukket ny arbejdskraft." if beloeb_post >= beloeb_pre else "→ Vis substitution, men primært nettotilvækst."}

4. DIFFERENCE-IN-DIFFERENCES VS. EU-KONTROLGRUPPE
   DiD-estimat: {model_did.params['did']:.2f} indekspoint
   {"Statistisk signifikant" if model_did.pvalues['did'] < 0.05 else "Ikke statistisk signifikant"} (p = {model_did.pvalues['did']:.4f})
   → Behandlingsgruppen (3. lande erhvervsordninger) {"voksede mere" if model_did.params['did'] > 0 else "voksede mindre"}
     end kontrolgruppen (EU-arbejdere) efter reformen.

5. ITS-RESULTATER
   Niveauspring ved reformen (β₂): {model_its.params['post_reform']:+,.0f} personer
   Trend-ændring efter reformen (β₃): {model_its.params['tid_efter_reform']:+,.0f} pr. måned
""")

print("=" * 70)
print("FILER GEMT:")
print(f"   1. {OUTPUT_DIR}tidsserie_overblik.png")
print(f"   2. {OUTPUT_DIR}behandlingsgruppe_detaljer.png")
print(f"   3. {OUTPUT_DIR}diff_in_diff_visual.png")
print(f"   4. {OUTPUT_DIR}supplerende_vaekst.png")
print("=" * 70)
