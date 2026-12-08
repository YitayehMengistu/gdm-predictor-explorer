"""Export the GDM predictor catalogue workbook to JSON datasets for the interactive explorer.
Input: GDM_Feature_Importance_Variable_Catalogue.xlsx (recalculated), run from the folder that holds it."""
import json, re, datetime, openpyxl, pandas as pd

SRC = 'GDM_Feature_Importance_Variable_Catalogue.xlsx'
CODE = open(__file__).read()
wb = openpyxl.load_workbook(SRC, data_only=True)
def sheet(name, nrows=None):
    rows = list(wb[name].values); hdr = rows[0]
    body = [r for r in rows[1:] if r[0] is not None]
    return pd.DataFrame(body[:nrows] if nrows else body, columns=hdr)

PLAIN = {
 'Maternal age': 'Mother\'s age at booking. Risk rises steadily with age, especially from the mid-30s.',
 'Ethnicity / race': 'Self-reported ethnic group. Some groups (e.g. South and East Asian) carry higher risk; it also proxies social and genetic factors, so models transport poorly between populations.',
 'Education': 'Highest education level; usually protective in models, acting as a marker of socioeconomic position.',
 'Household income / socioeconomic status': 'Income or socioeconomic category; reflects access, diet and lifestyle rather than biology.',
 'Residence / region': 'Urban/rural residence or region of living.',
 'Marital status': 'Marital or partnership status, a social context marker.',
 'Employment / occupation': 'Work status or occupation type.',
 'Religion': 'Stated religion, used as a predictor in one model (M006); ethically sensitive.',
 'Social network characteristics': 'Features of the woman\'s social network and support (used in one model, M073).',
 'Maternal own birth weight': 'The mother\'s own birth weight (early-life programming marker).',
 'BMI (pre-pregnancy or booking)': 'Body mass index before pregnancy or at the first visit - the single most widely used predictor.',
 'Body weight (pre-pregnancy or current)': 'Weight in kg before or early in pregnancy; overlaps strongly with BMI.',
 'Height': 'Maternal height; shorter stature is associated with higher risk in some populations.',
 'Waist / abdominal circumference': 'Waist or abdominal girth in early pregnancy - a simple marker of central fat.',
 'Waist-hip / waist-height ratio': 'Ratios describing fat distribution (waist relative to hips or height).',
 'Neck / mid-upper-arm circumference': 'Neck or upper-arm girth; cheap anthropometric proxies of adiposity.',
 'Skinfold thickness': 'Calliper measures of subcutaneous fat (e.g. sum of skinfolds).',
 'Body fat % / fat mass (BIA)': 'Body fat percentage or fat mass from bioimpedance scales.',
 'Visceral / subcutaneous fat (ultrasound or BIA)': 'Fat around the organs or under the skin, measured by first-trimester ultrasound or bioimpedance; strong but needs equipment.',
 'Gestational / interpregnancy weight change': 'Weight gained early in pregnancy or between pregnancies - one of the few changeable predictors.',
 'Previous GDM': 'GDM in an earlier pregnancy; often ranked at or near the top where women with a previous pregnancy are included.',
 'Previous-pregnancy glucose challenge value': 'The actual glucose result from screening in a previous pregnancy (history, not a test in this pregnancy).',
 'Parity': 'Number of previous births (including counts of vaginal or caesarean deliveries).',
 'Gravidity': 'Number of previous pregnancies.',
 'Previous macrosomia / large baby': 'A previous baby weighing over about 4 kg, or the first child\'s birth weight.',
 'Previous adverse obstetric outcome': 'Earlier stillbirth, perinatal death or other poor obstetric outcome.',
 'Previous miscarriage / abortion': 'History of miscarriage or pregnancy loss.',
 'Assisted reproduction / infertility treatment': 'Conception after IVF, ovulation induction or other fertility treatment.',
 'Multiple pregnancy': 'Twin or higher-order pregnancy.',
 'Age at menarche / menstrual irregularity': 'Early first period or irregular cycles - markers of reproductive-metabolic phenotype.',
 'Planned / unplanned pregnancy': 'Whether the pregnancy was planned; reflects pre-conception care and health behaviours.',
 'Age at first pregnancy / reproductive timing': 'Age at first pregnancy or year of first birth.',
 'Family history of diabetes': 'Diabetes (usually type 2) in a parent or sibling - a core, low-cost risk factor.',
 'Family history of hypertension / CVD / stroke': 'Hypertension, heart disease or stroke in relatives.',
 'Consanguinity': 'Parents of the woman (or the couple) related by blood.',
 'PCOS': 'Polycystic ovary syndrome, which carries insulin resistance.',
 'Chronic hypertension / hypertensive history': 'High blood pressure before pregnancy or use of antihypertensive drugs.',
 'Thyroid disease / thyroid autoimmunity': 'Hypothyroidism or positive thyroid antibodies.',
 'Prediabetes / history of high glucose': 'Known prediabetes, insulin resistance or previously raised glucose outside pregnancy.',
 'NAFLD / fatty liver': 'Fatty liver disease seen on ultrasound.',
 'Cardiovascular / renal / other chronic disease': 'Other long-term conditions (heart, kidney, endocrine, bowel, psychiatric).',
 'Medication / hormone use': 'Use of sex hormones, illicit drugs or other relevant medicines.',
 'Physical activity / sedentary behaviour': 'Exercise and sitting time; more activity is protective and changeable.',
 'Smoking / passive smoking': 'Active or second-hand smoking.',
 'Alcohol use': 'Alcohol consumption before or during early pregnancy.',
 'Dietary pattern / diet indices': 'Food groups (dairy, rice, meat, grains) or scored diet patterns such as inflammatory or insulinaemic indices.',
 'Micronutrient intake': 'Intake of vitamins and minerals (calcium, niacin, B6, folate, vitamin E, selenium) from food questionnaires.',
 'Sleep': 'Sleep duration or quality.',
 'Psychosocial / quality of life / health literacy': 'Quality-of-life scores (e.g. SF-8), stress, depression or health literacy.',
 'Environmental exposure': 'Air pollution, pesticides or home-renovation exposure.',
 'Fasting glucose (first visit / early pregnancy)': 'Blood glucose after an overnight fast at the first visit - no sugar drink. The most often top-ranked predictor.',
 'HbA1c': 'Average blood glucose over about 3 months, from one non-fasting blood test.',
 'Random / non-fasting glucose': 'Glucose measured at any time of day without fasting, or capillary glucose.',
 'Fasting insulin / C-peptide': 'Fasting insulin or C-peptide - markers of how hard the pancreas is working.',
 'Insulin-resistance indices (HOMA-IR, TyG, TyG-BMI, METS-IR)': 'Scores combining glucose, insulin, triglycerides or BMI to estimate insulin resistance.',
 'Other glycaemic markers (glycated albumin, 1,5-AG, fructosamine, urinary glucose)': 'Less common glucose-related markers, including sugar in the urine.',
 'Current-pregnancy glucose challenge / load value (INELIGIBLE input)': 'A sugar-drink test result from this pregnancy. Using it breaks the rule that prediction comes before diagnostic testing.',
 'Triglycerides': 'Blood fats raised with insulin resistance; a routine lipid test.',
 'HDL cholesterol': '"Good" cholesterol; higher levels are protective.',
 'LDL / total cholesterol': 'LDL, total or small dense LDL cholesterol.',
 'Lipid ratios (TG/HDL etc.)': 'Ratios such as triglyceride-to-HDL, markers of insulin resistance.',
 'Apolipoproteins / Lp(a) / phospholipids': 'Specialised lipid proteins and phospholipids.',
 'Liver enzymes (ALT, AST, GGT) and ratios': 'Liver function tests; raised ALT reflects liver fat and insulin resistance.',
 'Liver fat indices (HSI, FLI)': 'Scores estimating liver fat from routine values (e.g. hepatic steatosis index, fatty liver index).',
 'Uric acid': 'A routine blood test linked with insulin resistance.',
 'Renal markers (creatinine, urea, cystatin C, microglobulins)': 'Kidney-function blood tests.',
 'Serum ferritin / iron': 'Iron stores; high ferritin is associated with higher GDM risk.',
 'Proteins & other chemistry (albumin, bilirubin, bile acids, CK, bicarbonate)': 'Other routine chemistry values.',
 'White cell count & differential': 'White blood cells and their subtypes - markers of low-grade inflammation.',
 'Platelet indices': 'Platelet count and size.',
 'Haemoglobin / red cell indices': 'Haemoglobin, haematocrit and red-cell indices.',
 'Inflammatory ratios & markers (NLR, PLR, SII, CRP, IL-6)': 'Inflammation markers such as CRP or ratios of blood cell counts.',
 'Coagulation (APTT, TT, fibrinogen, t-PA)': 'Clotting tests and factors.',
 'Blood pressure (SBP, DBP, MAP)': 'Blood pressure at booking (systolic, diastolic or mean arterial pressure).',
 'Thyroid function (TSH, FT4, FT3)': 'Thyroid hormone levels.',
 'SHBG': 'Sex hormone-binding globulin; low levels signal insulin resistance.',
 'Sex / steroid hormones (progesterone, estradiol, cortisol, DHT)': 'Steroid and sex hormone levels.',
 'IGF axis (IGF-1, IGFBP-2)': 'Insulin-like growth factor and its binding proteins.',
 'Adiponectin': 'A hormone from fat tissue; low levels predict insulin resistance and GDM.',
 'Leptin & other adipokines (RBP4, FABP4, chemerin, sFRP4, vaspin, afamin, ANGPTL8, asprosin)': 'Other fat-tissue hormones studied as research biomarkers.',
 'Other novel protein biomarkers': 'Research proteins (e.g. NGAL, osteocalcin, galectin-3, immunoglobulins) not yet in routine use.',
 'PAPP-A / free beta-hCG': 'Placental proteins already measured in first-trimester Down syndrome screening where offered.',
 'PlGF / sFlt-1 / PP13 (pre-eclampsia markers)': 'Placental markers from pre-eclampsia screening.',
 'Second-trimester analytes (AFP, uE3, inhibin)': 'Second-trimester screening hormones; used in two models and measured later than most predictors.',
 'Genetic variants / polygenic risk score': 'Single gene variants or polygenic risk scores (some derived from routine NIPT sequencing).',
 'Metabolomic / lipidomic features': 'Small molecules or lipid species measured with mass spectrometry or NMR.',
 'Transcriptomic / cell-free nucleic acids (miRNA, cfDNA, cfRNA, circRNA)': 'Circulating RNA or cell-free DNA signals.',
 'Microbiome / virome': 'Gut bacteria or viruses from stool samples.',
 'Placental / fetal ultrasound and radiomics': 'Placental imaging features, radiomics or MRI.',
 'Gestational age at booking / measurement': 'Week of pregnancy when data were collected - often a data artefact rather than a risk factor.',
 'Estimated fetal weight / fetal biometry': 'Ultrasound estimate of the baby\'s size.',
 'Fetal sex / postnatal information (LEAKAGE)': 'Information known only after birth or later in pregnancy (baby\'s birthweight, fetal sex). Using it inflates accuracy (data leakage).',
 'Data or process artefact (calendar year, enrolment timing)': 'Data-collection details (e.g. year of measurement) that reflect the dataset, not the woman.',
}
DOMAIN_PLAIN = {
 1: 'Who the woman is: age, ethnicity, education, income and early-life factors.', 2: 'Body size and where fat is stored.',
 3: 'Previous pregnancies, births and fertility history.', 4: 'Diabetes and cardiovascular disease in relatives.',
 5: 'Existing conditions such as PCOS, hypertension or thyroid disease.', 6: 'Diet, activity, smoking, sleep and wellbeing.',
 7: 'Glucose and insulin measures that need no sugar drink.', 8: 'Blood fats and lipid ratios.',
 9: 'Routine liver, kidney, iron and other chemistry tests.', 10: 'Blood counts, inflammation and clotting.',
 11: 'Blood pressure at booking.', 12: 'Thyroid, sex-steroid and growth-factor hormones.', 13: 'Fat-tissue hormones and new research proteins.',
 14: 'Placental markers already measured in pregnancy screening programmes.', 15: 'Genetic, metabolomic, RNA and microbiome measurements.',
 16: 'Ultrasound, radiomics and MRI.', 17: 'Pregnancy-stage details, fetal measures and leakage variables.'}

meta = [{'label': 'export_explorer_data.py', 'value': CODE, 'type': 'code', 'lang': 'python'},
        {'label': 'Input', 'value': SRC + ' (recalculated; counts are live workbook formulas)'}]
def dump(name, rows):
    nan = lambda v: isinstance(v, float) and v != v
    rows = [{k: ('' if nan(v) and k not in NUMERIC else (None if nan(v) else v)) for k, v in r.items()} for r in rows]
    json.dump({'rows': rows, 'meta': meta}, open(name, 'w'), ensure_ascii=False, allow_nan=False)
NUMERIC = {'Models_n','Models_pct','Rankings_n','Rankings_pct','Rank1_n','Top3_n','Median_rank','Consensus_score','Year','Rank','Variables_n','Core_Est_n'}
def clean(v):
    if v is None: return None
    if isinstance(v, float): return None if v != v else round(v, 4)
    return v

cat = sheet('CATALOGUE', 93)
cat = cat[cat.Variable.notna()].reset_index(drop=True)
vid = {v: f'v{i+1:02d}' for i, v in enumerate(cat.Variable)}
dnum = lambda d: int(str(d).split()[0])
crow = []
for _, r in cat.iterrows():
    crow.append({'Var_ID': vid[r.Variable], 'Variable': r.Variable, 'Short': r.Variable.split(' (')[0], 'Domain_ID': f'd{dnum(r.Domain):02d}',
                 'Domain': str(r.Domain).split(' ', 1)[1], 'Subdomain': r.Subdomain, 'Plain': PLAIN.get(r.Variable, ''), 'Timing': r.Typical_Timing,
                 'Availability': r.Availability, 'Modifiable': r.Modifiable, 'Models_n': clean(r.Models_Using_n), 'Models_pct': clean(r.Models_Using_pct),
                 'Rankings_n': clean(r.Rankings_Naming_n), 'Rankings_pct': clean(r.Rankings_Naming_pct), 'Rank1_n': clean(r.Ranked_1st_n),
                 'Top3_n': clean(r.Ranked_Top3_n), 'Median_rank': clean(r.Median_Rank) if r.Median_Rank not in ('', None) else None,
                 'Consensus_score': clean(r.Consensus_Score), 'Tier': r.Tier, 'Reported_as': r.Reported_As or '', 'Ranking_studies': r.Ranking_Studies or '',
                 'Example_models': r.Example_Models or '', 'Note': r.Notes or ''})
assert all(c['Plain'] for c in crow), [c['Variable'] for c in crow if not c['Plain']]
dump('explorer_catalogue.json', crow)

fp = sheet('FI_PAPERS')
logdf = sheet('SCREENING_LOG_439')
year = dict(zip(logdf.P_ID, logdf.Year))
prow = []
for _, r in fp.iterrows():
    tops = [r[f'Rank_{i}'] for i in range(1, 11) if isinstance(r[f'Rank_{i}'], str) and r[f'Rank_{i}']]
    if isinstance(r.More_Ranks, str) and r.More_Ranks: tops += [x for x in r.More_Ranks.split('; ') if x]
    status = 'In consensus' if r.In_Consensus == 'Yes' else ('Excluded' if str(r.Exclusion_or_Gap).startswith('Excluded') else 'No ranking reported')
    url = r.URL if isinstance(r.URL, str) and r.URL.startswith('https://') else ''
    prow.append({'Record_ID': r.Record_ID, 'P_ID': r.P_ID, 'Master_ID': r.Master_ID, 'Study': r.Study, 'Year': clean(year.get(r.P_ID)),
                 'Access': 'Full text' if str(r.Evidence_Access).startswith('Full') else 'Abstract only', 'Access_detail': r.Evidence_Access,
                 'Method': r.Method, 'Method_Class': r.Method_Class, 'Model': r.Model, 'Setting': r.Setting_Timing, 'Sample': r.Sample,
                 'Candidates': r.Candidate_Features, 'Ordered': r.Ranking_Ordered, 'Completeness': r.Completeness, 'Rank_Source': r.Rank_Source,
                 'Top_Features': ' | '.join(tops), 'N_Features_Reported': len(tops), 'Direction': r.Direction_of_Effect or '', 'Other_Rankings': r.Other_Rankings or '',
                 'Status': status, 'Status_Reason': r.Exclusion_or_Gap or '', 'Flags': r.Flags or '', 'URL': url})
dump('explorer_papers.json', prow)

rl = sheet('RANKS_LONG')
rl = rl[rl.List == 'Main ranking'].copy()
rl['w'] = rl.Weight_Reciprocal_Rank.astype(float)
rl = rl.sort_values(['Record_ID', 'w'], ascending=[True, False])
rl['Best'] = ~rl.duplicated(['Record_ID', 'Canonical_Variable'])
mc = dict(zip(fp.Record_ID, fp.Method_Class))
rrow = []
for _, r in rl.iterrows():
    rrow.append({'Row_ID': f"{r.Record_ID}-{len(rrow)+1:03d}", 'Record_ID': r.Record_ID, 'Study': r.Study, 'Master_ID': r.Master_ID, 'Var_ID': vid[r.Canonical_Variable],
                 'Variable_Short': r.Canonical_Variable.split(' (')[0], 'Reported_Variable': r.Reported_Variable,
                 'Rank': int(r.Rank_Position) if clean(r.Rank_Position) not in ('', None) else None, 'List_Length': int(r.List_Length),
                 'Weight': round(float(r.w), 4), 'Status': 'In consensus' if r.In_Consensus == 'Yes' else 'Excluded',
                 'Best_In_Paper': 'Yes' if r.Best else 'No', 'Method_Class': mc.get(r.Record_ID, '')})
dump('explorer_ranks.json', rrow)

ds = sheet('DOMAIN_SUMMARY', 17)
drow = []
for _, r in ds.iterrows():
    n = dnum(r.Domain)
    drow.append({'Domain_ID': f'd{n:02d}', 'Domain_No': n, 'Domain': str(r.Domain).split(' ', 1)[1], 'Plain': DOMAIN_PLAIN[n],
                 'Variables_n': clean(r.Variables_in_Catalogue), 'Models_n': clean(r.Models_Using_Domain_n), 'Models_pct': clean(r.Models_Using_Domain_pct),
                 'Rankings_n': clean(r.Rankings_Naming_Domain_n), 'Rankings_pct': clean(r.Rankings_Naming_Domain_pct), 'Rank1_n': clean(r.Domain_Ranked_1st_n),
                 'Core_Est_n': clean(r.Core_or_Established_Variables), 'Top_Variable': r.Top_Variable_by_Consensus})
dump('explorer_domains.json', drow)

rd = list(wb['README'].values)
lab = {str(r[0]).strip(): r[1] for r in rd if r and r[0]}
M = [('screened', 'Records screened', lab['Records screened (all 439)'], 'All records in the 439-record bibliometric file'),
     ('eligible', 'Eligible GDM prediction papers', lab['Eligible records (285)'], 'Met the review eligibility rules'),
     ('fi_records', 'Papers reporting an importance analysis', lab['Importance records extracted (FI_PAPERS rows)'], 'Feature, variable-importance or attribution analysis found'),
     ('usable', 'With a usable ranking', lab['...with a usable ranking (ordered or named list)'], 'Ordered or named list of top variables available'),
     ('consensus', 'Rankings in the consensus', lab['...in the consensus set (denominator for importance shares)'], 'Denominator for importance shares'),
     ('excluded', 'Rankings excluded', lab['...excluded from consensus (diagnostic-window input or data leakage)'], 'Diagnostic-window inputs or data leakage'),
     ('noranking', 'Importance run, no ranking available', lab['...importance done but ranking not available'], 'Order only in an image, or not reported'),
     ('models', 'Models with named predictors', lab['Models with specified predictors (denominator for use shares)'], 'Denominator for use shares'),
     ('generic', 'Models described only generically', lab['Extracted models described only generically (no variable names)'], 'e.g. "routine clinical variables"'),
     ('variables', 'Harmonised variables', lab['Harmonised variables in catalogue'], 'Across 17 domains'),
     ('fulltext', 'Importance papers read in full', sum(1 for p in prow if p['Access'] == 'Full text'), 'Others from abstracts')]
dump('explorer_summary.json', [{'Metric_ID': a, 'Metric': b, 'Value': int(c), 'Note': d} for a, b, c, d in M])

srow = [{'P_ID': r.P_ID, 'Master_ID': r.Master_ID or '', 'Decision': r.Decision, 'Year': clean(r.Year), 'Title': r.Title, 'FI_Status': r.FI_Status,
         'Record_ID': r.Record_ID or ''} for _, r in logdf.iterrows()]
dump('explorer_screening.json', srow)
print(len(crow), len(prow), len(rrow), len(drow), len(M), len(srow))
