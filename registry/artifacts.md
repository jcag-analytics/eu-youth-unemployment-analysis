# Registre central des artefacts — Projet 2 Pipeline données européennes
# Fiches ajoutées par gate, numérotées ARTIFACT-NNN de manière continue.
# Statuts : RUNS, ERROR, OUTPUT-ABERRANT, UNVERIFIED.
# Les étapes (G0 à G10), les règles R0.x et les écarts DEV-NNN sont définis dans ../deviations.md.

[ARTIFACT-000]
Type          : config
Path          : requirements.txt + .gitignore + .gitattributes
Purpose       : Environnement Python et règles de versionnement du projet (G0)
Depends on    : -
Inputs        : -
Outputs       : requirements.txt (SHA256: 17422bd98a21b4d6c00b529c9c6efdb4e3f9fbefe3473851adb7da7d60f81dee)
                .gitignore (SHA256: 916a189558ac8439365d5c32ff554c1c47fe47a7cf4fa6dbb0d771fa8b04d1c7)
                (empreinte mise à jour en G9 : ligne audit/ ajoutée, DEV-017)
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
                notebooks/02_data_cleaning.ipynb (SHA256: a71b336f23998f7e1cfaf55888a4163552963ca0170037358c59df1b8cbdb873)
                (hash mis à jour en G4 et G5 : sections ajoutées au notebook, ré-exécution ; CSV inchangé)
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
Path          : scripts/02_fetch_social_spending.py + data/clean/social_spending_clean.csv
Purpose       : Dépenses totales de protection sociale, % du PIB (spr_exp_type, remplace spr_exp_sum)
Depends on    : [ARTIFACT-000]
Inputs        : https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/spr_exp_type/A.TOTAL.PC_GDP.?format=SDMX-CSV&startPeriod=2000&endPeriod=2025
                (Eurostat LAST UPDATE : 26/10/26 23:00:00)
                data/raw/social_spending_raw.csv (SHA256: ceb6a0da3e1aed5a46d970720223a91bfd7a533f437361d32d4aea7eac46123d, non versionné)
Outputs       : data/clean/social_spending_clean.csv (6051 octets, SHA256: 4b9e61b4462f44634c0b38bdc9cc88e2cd6cdd5bbe8f01d2225396c4218b3710)
                scripts/02_fetch_social_spending.py (SHA256: e36ca177b4eca46a1d66cd0ff05c09aef5e51f79d23b44c09c96f54f1fb2779c)
                notebooks/02_data_cleaning.ipynb (SHA256: a71b336f23998f7e1cfaf55888a4163552963ca0170037358c59df1b8cbdb873)
Run command   : .venv/Scripts/python scripts/02_fetch_social_spending.py && .venv/Scripts/jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb
Expected      : 27 pays UE ; panel annuel complet ; période cohérente avec le dataset principal ; aucune valeur aberrante
Actual        : brut (907, 10) ; propre (432, 3) ; 27 pays x 16 années (2009-2024) ; 0 doublon ; 0 code inconnu ;
                11.63 à 38.05 ; marqueurs 17 p, 1 b ; 432/432 valeurs identiques au brut ; hash et alerte testés.
                Run précédent : ERROR (spr_exp_sum en HTTP 404, voir DEV-009).
Random seed   : -
Dependencies  : pandas==2.2.3, requests==2.31.0, jupyter==1.0.0
Execution time : 5s (collecte), 12s (notebook)
Executed at   : 2026-12-07 12:14 Europe/Paris
Status        : RUNS

[ARTIFACT-005]
Type          : script + dataset
Path          : scripts/03_fetch_gdp_pc.py + data/clean/gdp_pc_clean.csv
Purpose       : PIB par habitant en SPA, prix courants (nama_10_pc)
Depends on    : [ARTIFACT-000]
Inputs        : https://ec.europa.eu/eurostat/api/dissemination/sdmx/2.1/data/nama_10_pc/A.CP_PPS_EU27_2020_HAB.B1GQ.?format=SDMX-CSV&startPeriod=2000&endPeriod=2025
                (Eurostat LAST UPDATE : 07/12/26 11:00:00)
                data/raw/gdp_pc_raw.csv (SHA256: a4c5e420b6b1bcff2bc7d86362d3a8d914db8fb4728ee88b2984b0a436d29ec8, non versionné)
Outputs       : data/clean/gdp_pc_clean.csv (7377 octets, SHA256: eb662bf8a602fdeae1b59a739f87f53140fbafbb528764ab25821d4330ce5af9)
                scripts/03_fetch_gdp_pc.py (SHA256: 6baf8726ca8e81a763876fd98ea3462a30cdad6b76c378348c5d3ece7332aecd)
                notebooks/02_data_cleaning.ipynb (SHA256: a71b336f23998f7e1cfaf55888a4163552963ca0170037358c59df1b8cbdb873)
Run command   : .venv/Scripts/python scripts/03_fetch_gdp_pc.py && .venv/Scripts/jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb
Expected      : 27 pays UE ; panel annuel complet ; période cohérente avec le dataset principal ; aucune valeur aberrante
Actual        : brut (1044, 10) ; propre (459, 3) ; 27 pays x 17 années (2009-2025) ; 0 doublon ; 0 code inconnu ;
                10512.3 à 101645.4 ; marqueurs 22 p, 9 b ; 459/459 valeurs identiques au brut ; hash et alerte testés.
Random seed   : -
Dependencies  : pandas==2.2.3, requests==2.31.0, jupyter==1.0.0
Execution time : 4s (collecte), 12s (notebook)
Executed at   : 2026-12-07 12:14 Europe/Paris
Status        : RUNS

[ARTIFACT-006]
Type          : dataset
Path          : data/clean/merged_dataset.csv
Purpose       : Dataset d'analyse : chômage des jeunes, dépenses sociales et PIB par habitant par (pays, année)
Depends on    : [ARTIFACT-003], [ARTIFACT-004], [ARTIFACT-005]
Inputs        : data/clean/youth_unemp_clean.csv (SHA256: 1a132e2ae461344d95604ead501154aa615bd252740fbba458028eb2b9a19ac0)
                data/clean/social_spending_clean.csv (SHA256: 4b9e61b4462f44634c0b38bdc9cc88e2cd6cdd5bbe8f01d2225396c4218b3710)
                data/clean/gdp_pc_clean.csv (SHA256: eb662bf8a602fdeae1b59a739f87f53140fbafbb528764ab25821d4330ce5af9)
Outputs       : data/clean/merged_dataset.csv (11662 octets, SHA256: ee2e7c2960285eb13b852a736e92955c86cbc7cb5365bc409a7942d8b8dcdb48)
                notebooks/02_data_cleaning.ipynb (SHA256: a71b336f23998f7e1cfaf55888a4163552963ca0170037358c59df1b8cbdb873)
Run command   : .venv/Scripts/jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb
Expected      : 27 pays ; aucun doublon ; aucun NaN ; perte <= 30 % des observations de chômage
Actual        : shape (432, 5) ; 27/27 pays ; 2009-2024 ; 0 doublon ; 0 NaN ; 27/459 perdues (5.9 %, année 2025) ;
                valeurs identiques aux trois sources ; même SHA256 sur deux exécutions
Random seed   : -
Dependencies  : pandas==2.2.3, jupyter==1.0.0
Execution time : 11s (notebook complet)
Executed at   : 2026-12-07 12:18 Europe/Paris
Status        : RUNS

[ARTIFACT-007]
Type          : notebook + figure
Path          : notebooks/03_exploratory_analysis.ipynb + outputs/fig*.png
Purpose       : Analyse exploratoire et six figures à 150 dpi
Depends on    : [ARTIFACT-003], [ARTIFACT-006]
Inputs        : data/clean/youth_unemp_clean.csv (SHA256: 1a132e2ae461344d95604ead501154aa615bd252740fbba458028eb2b9a19ac0)
                data/clean/merged_dataset.csv (SHA256: ee2e7c2960285eb13b852a736e92955c86cbc7cb5365bc409a7942d8b8dcdb48)
Outputs       : notebooks/03_exploratory_analysis.ipynb (SHA256: aaf1f40cddbd0ff62929aa736cfb3f35dc1e90a7a5fbcdc4dcbdba16e89b82e1)
                (empreinte du 2026-12-07 13:55 : texte d'une cellule markdown modifié, sans ré-exécution ; code et sorties inchangés)
                outputs/fig1_youth_unemp_trends.png (119721 octets, SHA256: bffc786e9cf05782469378b0491585cf2ced8d6e338752d69a3b0603679c899f)
                outputs/fig2_heatmap.png (226704 octets, SHA256: b185c490a225a9c30aa24a0d5cea670d84cc0eb3375ead8aad01a980cef9088a)
                outputs/fig3_bar_last_year.png (68226 octets, SHA256: b56a33a06e789019b38570190eade1bc488563eaee212bf35356f7eeb4ed8df6)
                outputs/fig4_scatter_social_unemp.png (116387 octets, SHA256: 6250947c150c53086be1c5c8466839b300d50bf9a4d8bdc2694513c60926f4d4)
                outputs/fig5_boxplot_by_country.png (70075 octets, SHA256: 9bd311806945974b375c1b421789386f1a9738c3afe046fbc77f7bccbe1357cd)
                outputs/fig7_corr_matrix.png (85348 octets, SHA256: fb79b8c22ed7de32414439e46070426f9e1f38c5ad5cf84bd6625e5b8c63d66f)
Run command   : .venv/Scripts/jupyter nbconvert --to notebook --execute --inplace notebooks/03_exploratory_analysis.ipynb
Expected      : 5 à 6 PNG non vides à 150 dpi, avec titre, axes, légende ou échelle et source
Actual        : 6 PNG ; 6 images dans le notebook ; 0 erreur ; contrôle visuel après correction de deux
                chevauchements ; PNG identiques sur deux exécutions ; 45 nombres des interprétations retrouvés
Random seed   : 42 (bootstrap de l'intervalle de la figure 4)
Dependencies  : pandas==2.2.3, numpy==1.26.0, matplotlib==3.8.0, seaborn==0.13.2, jupyter==1.0.0
Execution time : 20s
Executed at   : 2026-12-07 13:11 Europe/Paris (légende de la figure 4, nuage de points : nama_10_pc retiré ; les autres figures sont identiques)
Status        : RUNS

[ARTIFACT-008]
Type          : notebook + model + figure
Path          : notebooks/04_regression.ipynb
Purpose       : OLS youth_unemp_rate ~ social_spending + gdp_pc (modèle 1), puis avec indicatrices d'année (modèle 2)
Depends on    : [ARTIFACT-006]
Inputs        : data/clean/merged_dataset.csv (SHA256: ee2e7c2960285eb13b852a736e92955c86cbc7cb5365bc409a7942d8b8dcdb48)
Outputs       : notebooks/04_regression.ipynb (SHA256: 7605057f95c4e6aa3d7d97f35deec64e1abb764eb5f78cdf2d97009a1ffaea09)
                outputs/regression_summary.txt (SHA256: efed39033631d067b5c5b4a9b99bd54edcee57ee463336f71b55b0cd54f6aee5 ; contient la date et l'heure du run)
                outputs/fig4_residuals.png (SHA256: ef71d2eae1e6da68f7f1de09d583a44b2efa7d7c79c346049db26dd5226e46c2)
Run command   : .venv/Scripts/jupyter nbconvert --to notebook --execute --inplace notebooks/04_regression.ipynb
Expected      : R² entre 0.10 et 0.60 (STOP si < 0 ou > 0.90) ; N = 432 (la plage 500-700 de l'exemple du
                document ne s'applique plus, voir DEV-007 et DEV-009)
Actual        : N = 432, 27 groupes. Modèle 1 : R² = 0.1375 ; social 0.169626 (p = 0.419432) ;
                PIB -0.000263 (p = 0.043034) ; F = 2.265 (p = 0.12390) ; BP p = 0.083770 ; DW = 0.125.
                Modèle 2 : R² = 0.2381 ; social 0.119577 (p = 0.573122) ; PIB -0.000196 (p = 0.082278) ;
                BP p = 0.000631 ; DW = 0.105.
                Deux exécutions : figure identique, résumé identique hors Date/Time.
Random seed   : 42
Dependencies  : pandas==2.2.3, numpy==1.26.0, scipy==1.16.3, statsmodels==0.14.6, matplotlib==3.8.0, jupyter==1.0.0
Execution time : 14s
Executed at   : 2026-12-07 12:47 Europe/Paris (ré-exécuté après reformulation sur le test F du modèle 2 ; résultats inchangés)
Status        : RUNS

[ARTIFACT-009]
Type          : config (documentation)
Path          : README.md + docs/analytical_summary.md + LICENSE
Purpose       : Documentation autoportante du repo pour un lecteur externe, licence MIT
Depends on    : [ARTIFACT-006], [ARTIFACT-007], [ARTIFACT-008]
Inputs        : notebooks/04_regression.ipynb (SHA256: 7605057f95c4e6aa3d7d97f35deec64e1abb764eb5f78cdf2d97009a1ffaea09)
Outputs       : 
                README.md (SHA256: e56435c557d8b888ef729fa522b04e28bbd03259e614c50084ec0440cd8215b1)
                docs/analytical_summary.md (SHA256: 79faaff424a326b3fce4cc18c822f8b40e2de0df7158452066f1b1f81a9ad55c)
                LICENSE (SHA256: fabe02619372bbbcef227f09c681133be7f5eacbeff627aa04a346376b46f640)
Run command   : - (fichiers rédigés ; contrôles automatiques exécutés en G8)
Expected      : aucun placeholder ni crochet ; aucun chemin personnel ; nombres des résultats présents dans
                les sorties ; arborescence conforme au repo
Actual        : 0 crochet ; 0 chemin personnel ; 0 email ; décimaux des résultats : 28/28 (README) et
                51/51 (synthèse) ; arborescence conforme ; activation PowerShell testée.
                Non testé : commandes macOS/Linux ; clone depuis GitHub (dépôt pas encore publié à la date ; testé depuis : ARTIFACT-012) ;
                séquence complète d'installation (prévue en G9, faite depuis : ARTIFACT-010).
Random seed   : -
Dependencies  : -
Execution time : -
Executed at   : 2026-12-07 14:00 Europe/Paris (phrase ajoutée au README sous Méthodologie ; empreintes revérifiées)
Status        : RUNS

[ARTIFACT-010]
Type          : test (clean room)
Path          : hors dépôt, dossier neuf p2cr_20261207_1316 dans le dossier Temp de Windows ;
                supprimé par l'auteur après validation de G9 (absence vérifiée le 2026-12-07 13:46)
Purpose       : Vérifier qu'un clone neuf, avec un environnement neuf, reproduit les résultats
                (test obligatoire du plan initial : environnement virtuel neuf, notebooks exécutés de bout en bout)
Depends on    : [ARTIFACT-000] à [ARTIFACT-009]
Inputs        : clone local du commit ce8f219 (29 fichiers suivis, aucun CSV brut)
                requirements.txt (SHA256: 17422bd98a21b4d6c00b529c9c6efdb4e3f9fbefe3473851adb7da7d60f81dee)
                bruts retéléchargés, identiques à la référence du 2026-12-07
Outputs       : aucun fichier versionné ; journaux et comparaisons non conservés (dossier supprimé le 2026-12-07)
Run command   : py -3.12 -m venv .venv_clean ; python -m pip install -r requirements.txt (cache vide) ;
                3 scripts de collecte ; 4 x jupyter nbconvert --to notebook --execute --inplace
Expected      : installation sans WARNING ni ERROR ; scripts et notebooks sans échec ; différences expliquées
Actual        : pip : code 0, 391 s, 0 WARNING, 0 ERROR, 1 notice (version plus récente de pip) ; pip check OK.
                Paquets : 113 contre 113, seule différence pip 25.0.1 (test) / 26.3 (développement).
                Scripts : 3/3, empreintes identiques à la référence. Notebooks : 4/4, code 0.
                19 fichiers comparés, 19 réécrits pendant le test : 3 CSV bruts, 4 CSV propres et 7 PNG
                identiques octet pour octet ; regression_summary.txt identique hors Date/Time.
                4 notebooks : octets différents (CRLF, horodatages, découpage des flux, heure statsmodels,
                message de cache de polices) ; sources et sorties identiques après ces normalisations.
                Console nbconvert : 2 avertissements par notebook (zmq Proactor ; noyau en TCP non chiffré),
                reproduits avec l'environnement de développement.
                0 chemin personnel dans les fichiers suivis et dans les sorties du test.
                Non testé : clonage depuis GitHub, activation de l'environnement, macOS/Linux.
Random seed   : 42 (notebooks)
Dependencies  : requirements.txt
Execution time : installation 391s ; notebooks 9s, 11s, 40s, 16s
Executed at   : 2026-12-07 13:35 Europe/Paris
Note          : modifications postérieures au commit testé (ce8f219) = documents et une cellule de texte
                du notebook 03, aucun code. Commits : 86f6015, 40ce1cd, 4eb52ba, 7f5d6c7 et le commit
                qui ajoute cette ligne.
Status        : RUNS

[ARTIFACT-011]
Type          : publication
Path          : https://github.com/jcag-analytics/eu-youth-unemployment-analysis
Purpose       : Publication en ligne — dépôt GitHub privé
Depends on    : [ARTIFACT-000] à [ARTIFACT-010]
Inputs        : commit publié 41b5637 (41b56375be0f7a179aadfe23d26edd3a106960af)
Outputs       : branche main du dépôt distant ; visibilité à la date : privée
Run command   : git push -u origin main
Expected      : origin/main au commit publié ; 21 commits ; rendu relu et validé ; dépôt non visible sans connexion
Actual        : git ls-remote origin refs/heads/main renvoie 41b56375be0f7a179aadfe23d26edd3a106960af ;
                les 21 commits sont présents sur origin/main ; relecture visuelle du rendu par le commanditaire
                validée (README avec ses sections et tableaux, 4 notebooks avec leurs figures rendues,
                deviations.md, docs/analytical_summary.md, registry/artifacts.md, figures PNG du dossier
                outputs, historique des commits attribué à jcag-analytics avec mention
                Co-Authored-By: Claude, test en navigation privée confirme le 404).
Random seed   : -
Dependencies  : git 2.55.0.windows.3
Execution time : 5s
Executed at   : 2026-12-07 16:28 Europe/Paris
Note          : le passage à la visibilité publique sera documenté par une fiche séparée s'il est autorisé
                par le commanditaire.
Status        : RUNS

[ARTIFACT-012]
Type          : test (clonage en ligne)
Path          : hors dépôt, dossier temporaire clone_test_20261207_165015 dans le dossier Temp de Windows,
                supprimé après le test (voir DEV-020)
Purpose       : Test de clonage depuis le dépôt GitHub en ligne
Depends on    : [ARTIFACT-011]
Inputs        : https://jcag-analytics@github.com/jcag-analytics/eu-youth-unemployment-analysis.git
                commit testé 02b36d8 (02b36d8dd4056a9c6c51ae1b44a2ba4737177f67)
Outputs       : aucun fichier versionné
Run command   : git clone https://jcag-analytics@github.com/jcag-analytics/eu-youth-unemployment-analysis.git
Expected      : 22 commits ; HEAD au commit testé ; mêmes fichiers suivis ; 7 PNG et 4 notebooks complets
Actual        : clone réussi, 22 commits présents, HEAD identique, liste des fichiers suivis identique à la
                copie locale (29 fichiers, contenu identique octet pour octet), 7 PNG du dossier outputs
                présents, 4 notebooks présents avec leurs cellules.
Random seed   : -
Dependencies  : git 2.55.0.windows.3
Execution time : non mesuré
Executed at   : 2026-12-07 16:50 Europe/Paris
Note          : l'exécution n'a pas été refaite depuis le clone en ligne ; la reproductibilité du code reste
                attestée par ARTIFACT-010 (salle blanche à partir de la source).
Status        : RUNS

