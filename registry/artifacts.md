# Registre central des artefacts — Projet 2 Pipeline données européennes
# Fiches ajoutées par gate, numérotées ARTIFACT-NNN de manière continue.
# Statuts : RUNS, ERROR, OUTPUT-ABERRANT, UNVERIFIED.

[ARTIFACT-000]
Type          : config
Path          : requirements.txt + .gitignore + .gitattributes
Purpose       : Environnement Python et règles de versionnement du projet (G0)
Depends on    : -
Inputs        : -
Outputs       : requirements.txt (SHA256: 17422bd98a21b4d6c00b529c9c6efdb4e3f9fbefe3473851adb7da7d60f81dee)
                .gitignore (SHA256: 320e591d180d8b7f9d6e4a9de4d6c685cfbb83243949731163b134ef1db342b8)
                .gitattributes (SHA256: f7a7934fede87b3016fd7110752460341a3411741342d5ad381bd8640df9d02d)
Run command   : py -3.12 -m venv .venv && .venv/Scripts/python -m pip install -r requirements.txt
Expected      : installation sans erreur ; imports utilisés par les gates OK ; notebook jetable exécutable
Actual        : .venv reconstruit ; pip exit 0 ; pip check OK ; Python 3.12.10 ; notebook 7.6.6 ;
                imports + OLS + diagnostics OK ; 0 sortie stderr ; figures en image/png avec
                %matplotlib inline (DEV-005). Run précédent : ERROR (voir DEV-001).
Random seed   : 42 (test jetable uniquement)
Dependencies  : pandas==2.2.3, numpy==1.26.0, scipy==1.16.3, statsmodels==0.14.6, matplotlib==3.8.0, seaborn==0.13.2, jupyter==1.0.0, requests==2.31.0
Execution time : 294s (pip install)
Executed at   : 2026-12-07 07:27 Europe/Paris
Status        : RUNS

[ARTIFACT-001]
Type          : script + dataset
Path          : (non créés : STOP en G1)
Purpose       : Récupération API Eurostat une_rt_a (youth unemployment 15-24, UE-27, 2000-2025)
Depends on    : [ARTIFACT-000]
Inputs        : https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/une_rt_a/A.PC.TOTAL.Y15-24.T.?format=SDMX-CSV&startPeriod=2000&endPeriod=2025
Outputs       : -
Run command   : -
Expected      : Shape minimum (500, 5), colonnes incluant geo, TIME_PERIOD, OBS_VALUE
Actual        : HTTP 400 INVALID_QUERY_NB_FILTERS. Diagnostic en mémoire avec la clé A.Y15-24.PC_ACT.T. :
                HTTP 200, shape (618, 11) ; UE-27 : 469 valeurs, 27 pays seulement à partir de 2009
Random seed   : -
Dependencies  : pandas==2.2.3, requests==2.31.0
Execution time : -
Executed at   : 2026-12-07 11:48 Europe/Paris
Status        : ERROR
