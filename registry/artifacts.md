# Registre central des artefacts — Projet 2 Pipeline données européennes
# Fiches ajoutées par gate, numérotées ARTIFACT-NNN de manière continue.
# Statuts : RUNS, ERROR, OUTPUT-ABERRANT, UNVERIFIED.

[ARTIFACT-000]
Type          : config
Path          : requirements.txt + .gitignore
Purpose       : Environnement Python et règles de versionnement du projet (G0)
Depends on    : -
Inputs        : -
Outputs       : requirements.txt (SHA256: f8deece130931363f35b3999afd923edb06eeef72bf7de8e2857d2764858c9cf)
                .gitignore (SHA256: 5ead4d045f1b326705447c89d6aef666bf43935e0024391f4f55639ce129220a)
Run command   : py -3.12 -m venv .venv && .venv/Scripts/python -m pip install -r requirements.txt
Expected      : installation sans erreur ; imports utilisés par les gates OK ; notebook jetable exécutable
Actual        : pip exit 0 ; pip check OK ; Python 3.12.10 ; notebook 7.6.6 ; notebook jetable OK ;
                "import statsmodels.api" en ImportError (_lazywhere absent de scipy 1.16.3, non piné)
Random seed   : -
Dependencies  : pandas==2.2.0, numpy==1.26.0, statsmodels==0.14.1, matplotlib==3.8.0, seaborn==0.13.2, jupyter==1.0.0, requests==2.31.0
Execution time : 425s (pip install)
Executed at   : 2026-12-07 06:50 Europe/Paris
Status        : ERROR
