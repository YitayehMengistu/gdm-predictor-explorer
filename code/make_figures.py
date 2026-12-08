"""Publication figures for the GDM feature-importance synthesis.
Inputs: data/explorer_*.json (exported from GDM_Feature_Importance_Variable_Catalogue.xlsx by export_explorer_data.py).
Outputs: Figure1-4 as vector PDF, 600-dpi PNG and LZW TIFF, sized for a 174 mm double-column width."""
import json, os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle
from matplotlib.lines import Line2D
from PIL import Image

OUT = 'figures'  # run from the repository root
os.makedirs(OUT, exist_ok=True)
plt.rcParams.update({'font.family': ['Liberation Sans', 'Arial', 'DejaVu Sans'], 'font.size': 7.5, 'pdf.fonttype': 42, 'ps.fonttype': 42,
                     'axes.linewidth': 0.6, 'xtick.major.width': 0.6, 'ytick.major.width': 0.6,
                     'axes.edgecolor': '#555555', 'xtick.color': '#333333', 'ytick.color': '#333333', 'text.color': '#1a1a1a'})
BLUE, ORANGE, GREY, INK, MUTED = '#257de0', '#f47230', '#a8a8a8', '#1a1a1a', '#666666'
MM = 1 / 25.4
L = lambda k: json.load(open(f'data/explorer_{k}.json'))['rows']
C, P, R, D, S = L('catalogue'), L('papers'), L('ranks'), L('domains'), L('summary')
SUM = {r['Metric_ID']: r['Value'] for r in S}


def save(fig, name):
    fig.savefig(f'{OUT}/{name}.pdf')
    fig.savefig(f'{OUT}/{name}.png', dpi=600)
    Image.open(f'{OUT}/{name}.png').convert('RGB').save(f'{OUT}/{name}.tiff', compression='tiff_lzw', dpi=(600, 600))
    plt.close(fig)


# ---------------- Figure 1: flow diagram ----------------
scr = L('screening')
inc = [r for r in scr if r['Decision'] == 'Included']
cnt = lambda s: sum(1 for r in inc if r['FI_Status'] == s)
no_fi = {'reg': cnt('No importance analysis indicated (regression/score or biomarker study); full text not checked'),
         'ml': cnt('Machine-learning model - abstract silent on importance; full text not checked'),
         'eff': cnt('Effect-size or selection statement in abstract (not an importance analysis); full text not checked'),
         'men': cnt('Importance analysis mentioned - ranking not in abstract; full text not checked')}
excl = [p for p in P if p['Status'] == 'Excluded']
n_dw = sum(1 for p in excl if 'leakage' not in p['Status_Reason'].lower())
n_lk = len(excl) - n_dw
n_nr = sum(1 for p in P if p['Status'] == 'No ranking reported')
assert sum(no_fi.values()) + SUM['fi_records'] == SUM['eligible']

fig = plt.figure(figsize=(174 * MM, 150 * MM))
ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(0, 174); ax.set_ylim(0, 150); ax.axis('off')

def box(x, y, w, h, text, main=True, fs=7.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle='round,pad=0,rounding_size=1.5', lw=0.7,
                                ec=INK if main else MUTED, fc='white' if main else '#f4f4f4'))
    ax.text(x + w / 2, y + h / 2, text, ha='center', va='center', fontsize=fs, linespacing=1.35, wrap=True)

def arrow(x1, y1, x2, y2):
    ax.annotate('', xy=(x2, y2), xytext=(x1, y1), arrowprops=dict(arrowstyle='-|>', lw=0.7, color=INK, shrinkA=0, shrinkB=0, mutation_scale=7))

mx, mw, mh = 8, 70, 15
ys = [130, 101, 72, 43, 14]
main = [f"Records in the bibliometric corpus (Scopus)\nn = {SUM['screened']}",
        f"Eligible GDM risk-prediction model studies\nn = {SUM['eligible']}",
        f"Studies reporting a feature-importance analysis\nn = {SUM['fi_records']}",
        f"Studies with a usable ranking in text or tables\nn = {SUM['usable']}",
        f"Rankings in the consensus set\nn = {SUM['consensus']}"]
for y, t in zip(ys, main):
    box(mx, y, mw, mh, t)
for a, b in zip(ys[:-1], ys[1:]):
    arrow(mx + mw / 2, a, mx + mw / 2, b + mh)
side = [(ys[0] - 14.5, 12, f"Excluded: not an eligible prediction-model study\nn = {SUM['screened'] - SUM['eligible']}"),
        (ys[1] - 19, 22, f"No importance analysis identified  n = {sum(no_fi.values())}\n"
                         f"  Regression, score or biomarker study: {no_fi['reg']}\n"
                         f"  Machine learning, abstract silent (full text pending): {no_fi['ml']}\n"
                         f"  Effect-size statement only: {no_fi['eff']}\n"
                         f"  Importance mentioned, no ranking in abstract: {no_fi['men']}"),
        (ys[2] - 14.5, 12, f"Importance analysis without a usable ranking\n(order in a figure only, or not reported)  n = {n_nr}"),
        (ys[3] - 14.5, 15, f"Excluded from the consensus  n = {len(excl)}\n  Diagnostic-window inputs (to 24–28 weeks): {n_dw}\n  Post-delivery information (leakage): {n_lk}")]
sx, sw = 92, 76
for y, h, t in side:
    ax.add_patch(FancyBboxPatch((sx, y), sw, h, boxstyle='round,pad=0,rounding_size=1.5', lw=0.6, ec=MUTED, fc='#f4f4f4'))
    ax.text(sx + 3, y + h / 2, t, ha='left', va='center', fontsize=6.8, linespacing=1.35, color='#333333')
    ax.annotate('', xy=(sx, y + h / 2), xytext=(mx + mw / 2, y + h / 2),
                arrowprops=dict(arrowstyle='-|>', lw=0.6, color=MUTED, shrinkA=0, shrinkB=0, mutation_scale=6))
ax.text(mx + mw / 2 + 2, ys[4] - 6, f"Use counts: {SUM['models']} models with named predictors (of 229 extracted;\n{SUM['generic']} described only generically). Variables mapped to a 93-item vocabulary.",
        ha='center', va='top', fontsize=6.6, color=MUTED, linespacing=1.35)
save(fig, 'Figure1_flow')

# ---------------- Figure 2: use vs importance ----------------
rows = [r for r in C if not str(r['Tier']).startswith('Not valid')]
fig, ax = plt.subplots(figsize=(174 * MM, 112 * MM))
fig.subplots_adjust(left=0.08, right=0.985, top=0.97, bottom=0.11)
ax.add_patch(Rectangle((15, 25), 45, 45, fc=BLUE, alpha=0.07, lw=0, zorder=0))
ax.text(39.4, 26.5, 'Core zone', color=BLUE, fontsize=7, ha='right', va='bottom')
for v in (10,):
    ax.axvline(v, ls=(0, (3, 3)), lw=0.6, color='#888888', zorder=1)
    ax.axhline(v, ls=(0, (3, 3)), lw=0.6, color='#888888', zorder=1)
size = lambda r: 14 + 38 * (r['Rank1_n'] or 0)
for tier, fc, ec, a, z in [('other', GREY, 'white', 0.85, 2), ('Established', BLUE, BLUE, 0.35, 3), ('Core', BLUE, 'white', 1, 4)]:
    sel = [r for r in rows if (r['Tier'] == tier) or (tier == 'other' and r['Tier'] not in ('Core', 'Established'))]
    ax.scatter([100 * (r['Models_pct'] or 0) for r in sel], [100 * (r['Rankings_pct'] or 0) for r in sel],
               s=[size(r) for r in sel], c=fc, edgecolors=ec, linewidths=0.8, alpha=a, zorder=z)
labels = {  # dx, dy (points), ha
    'Fasting glucose': (10, 4, 'left'), 'BMI': (-8, 4, 'right'), 'Maternal age': (8, -8, 'left'),
    'Family history of diabetes': (7, 1, 'left'), 'Previous GDM': (-9, 6, 'right'), 'Triglycerides': (7, -6, 'left'),
    'HbA1c': (9, -2, 'left'), 'Body weight': (-6, 5, 'right'), 'Blood pressure': (8, 1, 'left'),
    'Ethnicity / race': (6, 3, 'left'), 'Metabolomic / lipidomic features': (9, -2, 'left'),
    'Genetic variants / polygenic risk score': (3, -9, 'left')}
names = {'Ethnicity / race': 'Ethnicity', 'Metabolomic / lipidomic features': 'Metabolomic features', 'Genetic variants / polygenic risk score': 'Polygenic scores'}
for r in rows:
    if r['Short'] in labels:
        dx, dy, ha = labels[r['Short']]
        ax.annotate(names.get(r['Short'], r['Short']), (100 * r['Models_pct'], 100 * r['Rankings_pct']), xytext=(dx, dy),
                    textcoords='offset points', ha=ha, va='center', fontsize=7, color=INK)
ax.set_xlim(-1.5, 41); ax.set_ylim(-3, 64)
ax.set_xlabel(f"Models using the variable (% of {SUM['models']} models with named predictors)")
ax.set_ylabel(f"Rankings naming the variable (% of {SUM['consensus']} rankings)")
for s in ('top', 'right'): ax.spines[s].set_visible(False)
ax.grid(color='#e6e6e6', lw=0.5, zorder=0); ax.set_axisbelow(True)
h = [Line2D([], [], marker='o', ls='', mfc=BLUE, mec='white', ms=6, label='Core'),
     Line2D([], [], marker='o', ls='', mfc=(0.145, 0.49, 0.878, 0.35), mec=BLUE, ms=6, label='Established'),
     Line2D([], [], marker='o', ls='', mfc=GREY, mec='white', ms=6, label='Emerging or rarely used')]
h += [Line2D([], [], marker='o', ls='', mfc='white', mec='#555555', ms=(size({'Rank1_n': k}) ** 0.5), label=f'Ranked first {k}×') for k in (1, 3, 8)]
ax.legend(handles=h, loc='upper left', frameon=False, fontsize=6.8, labelspacing=0.9, borderaxespad=0.6)
save(fig, 'Figure2_use_vs_importance')

# ---------------- Figure 3: rank heatmap ----------------
cons = [p for p in P if p['Status'] == 'In consensus']
order_m = ['SHAP / Shapley', 'Permutation / drop-column', 'Tree-based (impurity/gain)', 'Wrapper / Boruta-RFE']
mkey = lambda p: order_m.index(p['Method_Class']) if p['Method_Class'] in order_m else len(order_m)
cons.sort(key=lambda p: (mkey(p), p['Year'], p['Study']))
best = [r for r in R if r['Status'] == 'In consensus' and r['Best_In_Paper'] == 'Yes']
vars_ = sorted([c for c in C if (c['Rankings_n'] or 0) > 0], key=lambda c: (-c['Consensus_score'], -c['Rankings_n'], c['Short']))[:30]
vi = {v['Var_ID']: i for i, v in enumerate(vars_)}; pi = {p['Record_ID']: j for j, p in enumerate(cons)}
fig = plt.figure(figsize=(174 * MM, 178 * MM))
ax = fig.add_axes([0.255, 0.035, 0.735, 0.78])
SHORTN = {'Family history of hypertension / CVD / stroke': 'Family history of hypertension or CVD', 'Household income / socioeconomic status': 'Household income or SES', 'Previous-pregnancy glucose challenge value': 'Previous-pregnancy glucose test', 'Prediabetes / history of high glucose': 'Prediabetes or high glucose history', 'Metabolomic / lipidomic features': 'Metabolomic features', 'Planned / unplanned pregnancy': 'Planned or unplanned pregnancy', 'Waist / abdominal circumference': 'Waist circumference', 'White cell count & differential': 'White cell count', 'Visceral / subcutaneous fat': 'Visceral or subcutaneous fat', 'Fasting insulin / C-peptide': 'Fasting insulin or C-peptide', 'Serum ferritin / iron': 'Ferritin or iron', 'Proteins & other chemistry': 'Other chemistry (e.g. CK)', 'Ethnicity / race': 'Ethnicity'}
nV, nP = len(vars_), len(cons)
for i in range(nV):
    if i % 2 == 0: ax.add_patch(Rectangle((-0.5, i - 0.5), nP, 1, fc='#f3f3f3', lw=0, zorder=0))
alpha = lambda rk: 1 if rk == 1 else 0.78 if rk == 2 else 0.6 if rk == 3 else 0.45 if rk <= 5 else 0.3 if rk <= 10 else 0.16
for r in best:
    if r['Var_ID'] not in vi or r['Record_ID'] not in pi: continue
    i, j = vi[r['Var_ID']], pi[r['Record_ID']]
    if r['Rank'] is None:
        ax.add_patch(Rectangle((j - 0.42, i - 0.42), 0.84, 0.84, fc='white', ec=BLUE, lw=0.7, ls=(0, (2, 1.5)), zorder=2))
    else:
        a = alpha(r['Rank'])
        ax.add_patch(Rectangle((j - 0.42, i - 0.42), 0.84, 0.84, fc=BLUE, alpha=a, lw=0, zorder=2))
        ax.text(j, i, str(r['Rank']), ha='center', va='center', fontsize=5.6, color='white' if a >= 0.45 else INK, zorder=3)
ax.set_xlim(-0.5, nP - 0.5); ax.set_ylim(nV - 0.5, -0.5)
ax.set_yticks(range(nV)); ax.set_yticklabels([SHORTN.get(v['Short'], v['Short']) for v in vars_], fontsize=6.8)
ax.set_xticks(range(nP)); ax.set_xticklabels([p['Study'] for p in cons], rotation=90, fontsize=6.3)
ax.xaxis.tick_top(); ax.tick_params(length=0, pad=2)
for s in ax.spines.values(): s.set_visible(False)
# method brackets
groups = []
for j, p in enumerate(cons):
    g = p['Method_Class'] if p['Method_Class'] in order_m else 'Other'
    if groups and groups[-1][0] == g: groups[-1][2] = j
    else: groups.append([g, j, j])
short = {'SHAP / Shapley': 'SHAP', 'Permutation / drop-column': 'Permutation', 'Tree-based (impurity/gain)': 'Tree-based', 'Wrapper / Boruta-RFE': 'Boruta/RFE', 'Other': 'Other'}
trans = ax.get_xaxis_transform()
for g, a, b in groups:
    ax.plot([a - 0.35, b + 0.35], [1.205, 1.205], transform=trans, color=INK, lw=0.7, clip_on=False)
    ax.text((a + b) / 2, 1.215, short[g], transform=trans, ha='center', va='bottom', fontsize=6.8, clip_on=False)
    if b < nP - 1: ax.axvline(b + 0.5, color='white', lw=2.2, zorder=1.5)
# legend
lx = fig.add_axes([0.01, 0.905, 0.24, 0.08]); lx.axis('off'); lx.set_xlim(0, 10); lx.set_ylim(0, 4)
lx.text(0, 3.5, 'Rank in the paper’s own list', fontsize=6.8, va='center')
for k, (lab, a) in enumerate([('1', 1), ('2', 0.78), ('3', 0.6), ('4–5', 0.45), ('6–10', 0.3), ('11+', 0.16)]):
    lx.add_patch(Rectangle((k * 1.45, 1.6), 1.0, 1.0, fc=BLUE, alpha=a, lw=0)); lx.text(k * 1.45 + 0.5, 1.0, lab, ha='center', va='center', fontsize=6.2)
lx.add_patch(Rectangle((0, -0.4), 1.0, 1.0, fc='white', ec=BLUE, lw=0.7, ls=(0, (2, 1.5)))); lx.text(1.4, 0.1, 'Named without an order', fontsize=6.2, va='center')
save(fig, 'Figure3_rank_heatmap')

# ---------------- Figure 4: categories dumbbell ----------------
ds = sorted(D, key=lambda d: (-d['Rankings_pct'], -d['Models_pct']))
fig, ax = plt.subplots(figsize=(174 * MM, 108 * MM))
fig.subplots_adjust(left=0.36, right=0.85, top=0.84, bottom=0.08)
for i, d in enumerate(ds):
    a, b = 100 * d['Models_pct'], 100 * d['Rankings_pct']
    ax.plot([a, b], [i, i], color='#c4c4c4', lw=1.4, zorder=1, solid_capstyle='round')
    ax.scatter([a], [i], s=30, c=ORANGE, edgecolors='white', linewidths=0.8, zorder=3)
    ax.scatter([b], [i], s=30, c=BLUE, edgecolors='white', linewidths=0.8, zorder=4)
    ax.text(101, i, f"{b:.0f}% / {a:.0f}%", va='center', ha='left', fontsize=6.8, color=INK, clip_on=False)
ax.set_yticks(range(len(ds))); ax.set_yticklabels([d['Domain'].replace('Omics (genetic, metabolomic, transcriptomic, microbiome)', 'Omics (genetic, metabolomic, RNA, microbiome)') for d in ds], fontsize=7)
ax.set_ylim(len(ds) - 0.5, -0.5); ax.set_xlim(0, 100)
ax.set_xticks([0, 25, 50, 75, 100]); ax.set_xticklabels(['0%', '25%', '50%', '75%', '100%'])
ax.grid(axis='x', color='#e6e6e6', lw=0.5); ax.set_axisbelow(True)
for s in ('top', 'right', 'left'): ax.spines[s].set_visible(False)
ax.tick_params(axis='y', length=0)
ax.text(101, -0.95, 'Ranked / used', fontsize=6.8, color=MUTED, ha='left', va='center', clip_on=False)
h = [Line2D([], [], marker='o', ls='', mfc=BLUE, mec='white', ms=6, label=f"Rankings naming ≥1 variable from the category (% of {SUM['consensus']})"),
     Line2D([], [], marker='o', ls='', mfc=ORANGE, mec='white', ms=6, label=f"Models using ≥1 variable from the category (% of {SUM['models']})")]
ax.legend(handles=h, loc='lower left', bbox_to_anchor=(-0.02, 1.04), ncol=1, frameon=False, fontsize=6.8, handletextpad=0.3, labelspacing=0.6)
save(fig, 'Figure4_categories')
print(sorted(os.listdir(OUT)))
