"""Build the static index.html for GitHub Pages from src/explorer.html (the explorer page body).
Run from the repository root: python code/build_site.py"""
import re

body = open('src/explorer.html', encoding='utf-8').read()
body = re.sub(r'^<meta name="dash-[^"]+"(?: content="[^"]*")?>\n', '', body, flags=re.M)

REPO = 'https://github.com/YitayehMengistu/gdm-predictor-explorer'
head = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>GDM Predictor Explorer</title>
<meta name="description" content="Interactive catalogue of early-pregnancy predictors used in gestational diabetes (GDM) risk-prediction models, and how often published feature-importance analyses rank each one.">
<link rel="stylesheet" href="assets/theme.css">
<script src="assets/d3.v7.9.0.min.js"></script>
<script src="assets/dash-shim.js"></script>
</head>
<body>
<noscript><p class="gx-noscript">This explorer needs JavaScript. The underlying data are in the <a href="data/">data folder</a>.</p></noscript>
<div id="dash-root">
"""
foot = f"""
</div>
<footer class="gx-site-foot" id="about-this-site">
  <p><b>GDM Predictor Explorer</b> accompanies the manuscript <i>Which early-pregnancy variables predict gestational diabetes? A systematic synthesis of feature-importance analyses and a harmonised predictor catalogue</i> (in preparation). Numbers are provisional until the paper is published: extraction was AI-assisted and is being independently verified.</p>
  <p>Download the data: <a href="data/GDM_Feature_Importance_Variable_Catalogue.xlsx">catalogue workbook (xlsx)</a> · <a href="{REPO}/tree/main/data/csv">CSV files</a> · <a href="{REPO}/tree/main/data">JSON files</a> · <a href="{REPO}/tree/main/figures">figures</a>. Source code and how to cite: <a href="{REPO}">GitHub repository</a>.</p>
  <p>Data licensed CC BY 4.0; code licensed MIT. Not a clinical decision tool.</p>
</footer>
<script>dash.__runAll(); dash.__start();</script>
</body>
</html>
"""
open('index.html', 'w', encoding='utf-8').write(head + body + foot)
print('index.html written')
