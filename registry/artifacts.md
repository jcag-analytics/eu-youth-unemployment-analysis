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
Path          : scripts/01_fetch_eurostat_youth_unemp.py + data/raw/eurostat_youth_unemp.csv
Purpose       : Récupération API Eurostat une_rt_a (youth unemployment 15-24, % population active)
Depends on    : [ARTIFACT-000]
Inputs        : https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/une_rt_a/A.Y15-24.PC_ACT.T.?format=SDMX-CSV&startPeriod=2000&endPeriod=2025
                (Eurostat LAST UPDATE : 06/11/26 23:00:00)
Outputs       : data/raw/eurostat_youth_unemp.csv (44700 octets, non versionné)
                (SHA256: 876c87b498d2a37008abd32c62d70df8293170617822920f5166ae7c18098643)
                script (SHA256: a7ab9822d3dae83eb541c762eae57b30b90f2d6e93ed2998a796ffbf39ec67f1)
Run command   : .venv/Scripts/python scripts/01_fetch_eurostat_youth_unemp.py
Expected      : Shape minimum (500, 5), colonnes incluant geo, TIME_PERIOD, OBS_VALUE
Actual        : Shape (618, 11) ; colonnes présentes ; UE-27 : 469 valeurs, dont 459 sur 2009-2025
                (27 pays x 17 années) ; 0 doublon (geo, année) ; OBS_VALUE de 5.6 à 59.2 ;
                hash identique au 2e téléchargement ; alerte testée avec une référence fausse.
                Run précédent : ERROR (URL du document, voir DEV-006).
Random seed   : -
Dependencies  : pandas==2.2.3, requests==2.31.0
Execution time : 7s
Executed at   : 2026-12-07 11:54 Europe/Paris
Status        : RUNS

[ARTIFACT-002]
Type          : notebook
Path          : notebooks/01_data_validation.ipynb
Purpose       : Validation d'intégrité et de plausibilité des données brutes avant nettoyage
Depends on    : [ARTIFACT-001]
Inputs        : data/raw/eurostat_youth_unemp.csv (SHA256: 876c87b498d2a37008abd32c62d70df8293170617822920f5166ae7c18098643)
Outputs       : notebooks/01_data_validation.ipynb avec sorties (SHA256: afbe32b10560f612731e0e04fd92279006e6d9e9d25d895baf379373fe8ce5ad)
                (le hash change à chaque exécution : horodatages dans les métadonnées)
Run command   : .venv/Scripts/jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_validation.ipynb
Expected      : exécution sans erreur ; 27 pays UE ; aucun taux hors [0, 100] ; aucun code inconnu ;
                panel 2009-2025 complet (459)
Actual        : 8 cellules de code, 0 erreur, 0 stderr ; shape (618, 11) ; 37 geo dont 27/27 UE ;
                0 code inconnu ; 0 taux hors bornes ; 0 doublon ; années 2003-2025 ;
                459 observations UE-27 2009-2025 ; 29 marquées (19 b, 10 d)
Random seed   : -
Dependencies  : pandas==2.2.3, jupyter==1.0.0
Execution time : 15s
Executed at   : 2026-12-07 12:00 Europe/Paris
Status        : RUNS

[ARTIFACT-003]
Type          : notebook + dataset
Path          : notebooks/02_data_cleaning.ipynb + data/clean/youth_unemp_clean.csv
Purpose       : Nettoyage du dataset principal (UE-27, 2009-2025, une ligne par pays et année)
Depends on    : [ARTIFACT-001], [ARTIFACT-002]
Inputs        : data/raw/eurostat_youth_unemp.csv (SHA256: 876c87b498d2a37008abd32c62d70df8293170617822920f5166ae7c18098643)
Outputs       : data/clean/youth_unemp_clean.csv (5953 octets, SHA256: 1a132e2ae461344d95604ead501154aa615bd252740fbba458028eb2b9a19ac0)
                notebooks/02_data_cleaning.ipynb (SHA256: 8d57dd3455839787e5c665a58a116d858cdda8f7bb3be504c89b0e908a2935b2)
Run command   : .venv/Scripts/jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb
Expected      : 27 pays ; shape (459, 3) ; aucun NaN ; aucun doublon ; taux dans [0, 100]
Actual        : 618 -> 469 (UE-27) -> 459 (2009-2025) ; shape (459, 3) ; 27 pays x 17 années ;
                0 NaN ; 0 doublon ; taux 5.6 à 59.2 ; 459/459 valeurs identiques au brut ;
                CSV au même SHA256 sur deux exécutions
Random seed   : -
Dependencies  : pandas==2.2.3, jupyter==1.0.0
Execution time : 15s
Executed at   : 2026-12-07 12:03 Europe/Paris
Status        : RUNS

[ARTIFACT-004]
Type          : script + dataset
Path          : (non créés : STOP en G4)
Purpose       : Dépenses de protection sociale (spr_exp_sum)
Depends on    : [ARTIFACT-000]
Inputs        : https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/spr_exp_sum/?format=SDMX-CSV&startPeriod=2000&endPeriod=2025
Outputs       : -
Run command   : -
Expected      : dataset disponible, UE-27, période cohérente avec le dataset principal
Actual        : HTTP 404 ERR_NOT_FOUND_2 : SPR_EXP_SUM is not available for dissemination ;
                code absent du catalogue Eurostat. Décision de remplacement en attente.
Random seed   : -
Dependencies  : pandas==2.2.3, requests==2.31.0
Execution time : -
Executed at   : 2026-12-07 12:07 Europe/Paris
Status        : ERROR
