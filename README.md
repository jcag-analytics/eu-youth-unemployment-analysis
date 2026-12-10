# EU Youth Unemployment Analysis

Pipeline reproductible sur le chômage des jeunes de 15 à 24 ans dans l'UE-27, croisé avec les dépenses de protection sociale et le PIB par habitant publiés par Eurostat.

## Objectif

**Question** : d'un pays et d'une année à l'autre, le chômage des jeunes est-il associé au niveau des dépenses de protection sociale et au PIB par habitant ?

**Périmètre** : le jeu d'analyse fusionné couvre les 27 pays de l'UE de **2009 à 2024** (432 observations). Les figures qui ne portent que sur le chômage vont jusqu'en 2025.

**Réponse courte** : les modèles estimés ne détectent pas d'association avec les dépenses de protection sociale. L'association négative avec le PIB par habitant est fragile. Une association n'est pas une causalité.

## Résultats

Régression par moindres carrés ordinaires, 432 observations, erreurs standard groupées par pays (27 groupes), p-values calculées avec une loi de Student à 26 degrés de liberté. Détails dans `notebooks/04_regression.ipynb` et `outputs/regression_summary.txt`.

| | Modèle 1 | Modèle 2 (avec indicatrices d'année) |
|---|---|---|
| Dépenses sociales : coefficient (p) | 0.169626 (p = 0.419432) | 0.119577 (p = 0.573122) |
| PIB par habitant, pour 1 000 SPA (p) | -0.2630 (p = 0.043034) | -0.1960 (p = 0.082278) |
| R² / R² ajusté | 0.1375 / 0.1334 | 0.2381 / 0.2068 |

- **Dépenses de protection sociale** (% du PIB) : aucune association détectée dans les deux modèles. Dans le modèle 1, l'intervalle de confiance à 95 % va de -0.255363 à 0.594616. Cela ne prouve pas que l'association soit nulle.
- **PIB par habitant** (en standards de pouvoir d'achat, SPA) : dans le modèle 1, 1 000 SPA de plus sont associés à -0.2630 point de chômage des jeunes (IC95 de -0.5171 à -0.0089). Le résultat est fragile : dans le modèle 2, la p-value dépasse 0,05.
- **Test d'ensemble du modèle 1** : F = 2.265 (p = 0.12390). On ne peut pas rejeter, au seuil de 5 %, que ses deux coefficients soient nuls ensemble.
- **Test d'ensemble du modèle 2** : F = 17.018 (p = 5.69e-10). Il porte sur la nullité conjointe des 17 coefficients hors constante, indicatrices d'année comprises, et ne renseigne pas sur une variable en particulier.
- **Choix des erreurs standard** : avec des erreurs classiques, qui supposent des observations indépendantes, les dépenses sociales auraient paru passer sous le seuil de 5 % (p = 0.026205).

**Rappel : une association n'est pas une causalité.** Ces coefficients ne disent pas ce qui se passerait si un pays modifiait ses dépenses ou son PIB.

## Limites

- **27 groupes** est un nombre modeste pour des erreurs groupées : les p-values et les intervalles sont approximatifs.
- **R² faible** : 0.1375 pour le modèle 1 et 0.2381 pour le modèle 2. L'essentiel des écarts reste inexpliqué.
- **Irlande et Luxembourg** : les 26 observations dont la valeur ajustée par le modèle 1 est inférieure à 15 sont toutes les leurs, avec 26 résidus positifs. Eurostat explique en partie leur PIB par habitant élevé par l'emploi de nombreux non-résidents au Luxembourg et, en Irlande, par de grandes multinationales détenant de la propriété intellectuelle (<https://ec.europa.eu/eurostat/statistics-explained/index.php?title=GDP_per_capita,_consumption_per_capita_and_price_level_indices>, consultée le 2026-12-07).
- **Durbin-Watson** : 0.125 (modèle 1) et 0.105 (modèle 2). Ce test, calculé sur des pays mis bout à bout, est à lire avec prudence ; l'autocorrélation des résidus à l'intérieur de chaque pays, 0.953 et 0.962, confirme une forte persistance.
- **Extensions possibles**, non réalisées : réestimer sans l'Irlande et le Luxembourg ; ajouter des effets fixes par pays.

La liste complète des limites est dans `docs/analytical_summary.md`.

## Sources de données

| Jeu Eurostat | Série utilisée | Mesure | Période retenue |
|---|---|---|---|
| `une_rt_a` | `A.Y15-24.PC_ACT.T.` | taux de chômage des 15-24 ans, % de la population active | 2009-2025 |
| `spr_exp_type` | `A.TOTAL.PC_GDP.` | dépenses totales de protection sociale, % du PIB | 2009-2024 |
| `nama_10_pc` | `A.CP_PPS_EU27_2020_HAB.B1GQ.` | PIB par habitant en SPA, prix courants | 2009-2025 |

- `spr_exp_type` remplace `spr_exp_sum`, qui n'est plus diffusé par Eurostat.
- Les données sont récupérées par l'API SDMX d'Eurostat. Les URL exactes, la date de récupération (2026-12-07) et les SHA256 de référence sont dans `scripts/`.
- **Taille mesurée** : 203 406 octets pour les trois fichiers bruts (versionnés) et 31 043 octets pour les quatre fichiers nettoyés (versionnés).

**Réutilisation des données.** Voir « Licence et réutilisation des données » plus bas, dans la section « Données brutes versionnées, licence et révision d'Eurostat ».

## Données brutes versionnées, licence et révision d'Eurostat

### Provenance des trois fichiers bruts

Source : Eurostat. Les trois fichiers de `data/raw/` sont les téléchargements de l'API SDMX d'Eurostat, versionnés tels qu'ils ont été reçus : chaque script écrit les octets de la réponse sans les modifier. Les transformations (filtrage sur l'UE-27 et la période, renommage, fusion) sont décrites dans `scripts/` et `notebooks/`. Eurostat n'est pas responsable de ces modifications ni des analyses qui en sont tirées.

| Jeu Eurostat | Fichier | Octets | `LAST UPDATE` du fichier | Téléchargé le | SHA256 |
|---|---|---|---|---|---|
| `une_rt_a` | `data/raw/eurostat_youth_unemp.csv` | 44 700 | 06/11/26 23:00:00 | 2026-12-07 | `876c87b498d2a37008abd32c62d70df8293170617822920f5166ae7c18098643` |
| `spr_exp_type` | `data/raw/social_spending_raw.csv` | 67 381 | 26/10/26 23:00:00 | 2026-12-07 | `ceb6a0da3e1aed5a46d970720223a91bfd7a533f437361d32d4aea7eac46123d` |
| `nama_10_pc` | `data/raw/gdp_pc_raw.csv` | 91 325 | 07/12/26 11:00:00 | 2026-12-07 | `a4c5e420b6b1bcff2bc7d86362d3a8d914db8fb4728ee88b2984b0a436d29ec8` |

Total : 203 406 octets. Chaque script de `scripts/` garde le SHA256 de référence de son fichier et affiche un avertissement si un nouveau téléchargement diffère.

### Licence et réutilisation des données

Conditions d'Eurostat (avis d'Eurostat : https://ec.europa.eu/eurostat/help/copyright-notice, relu par le commanditaire le 2026-12-10) : la source (Eurostat) doit être citée, les modifications doivent être indiquées, et la réutilisation est libre, y compris commerciale.

Source : Eurostat (jeux de données ESTAT:UNE_RT_A, ESTAT:SPR_EXP_TYPE et ESTAT:NAMA_10_PC, codes lus dans la colonne `DATAFLOW` des trois bruts), date d'accès 2026-12-07 pour les trois jeux. Les données ont été filtrées, nettoyées et recalculées par l'auteur de ce dépôt ; ces transformations sont décrites dans les scripts et les notebooks ; Eurostat n'est pas responsable des résultats présentés ici.

- `data/raw/` contient les téléchargements non modifiés. Le fichier `social_spending_raw.csv` contient 19 lignes du Royaume-Uni (années 2000 à 2018), pays tiers depuis 2020. Ces lignes relèvent de la rubrique « pays tiers » de l'avis d'Eurostat, qui n'autorise pas la réutilisation commerciale.
- Ces lignes ne servent à aucun calcul : les analyses portent sur les 27 pays de l'UE seulement (les quatre fichiers de `data/clean/` ne contiennent que ces 27 codes).
- Ces autres codes sont l'AELE (IS, NO, CH), des pays candidats ou candidats potentiels à l'UE (AL, BA, ME, MK, RS, TR, XK) et des agrégats calculés par Eurostat (EA…, EU27_2020). L'AELE et les agrégats ne soulèvent pas de réserve dans l'avis d'Eurostat. L'auteur n'a pas établi si XK (Kosovo, candidat potentiel) relève de la mention « pays candidats ou adhérents » de l'avis ; par prudence, ses lignes sont traitées comme celles du Royaume-Uni pour un usage commercial.
- Le code est publié sous la licence de `LICENSE` (licence MIT). Les données de `data/raw/` relèvent des conditions d'Eurostat ci-dessus ; pour une réutilisation commerciale, retirer d'abord les lignes UK et, par prudence, XK des fichiers de `data/raw/`.
- Avis d'Eurostat : <https://ec.europa.eu/eurostat/help/copyright-notice>, relu par le commanditaire le 2026-12-10. À vérifier par tout réutilisateur.

### Retrouver exactement les résultats publiés

Exécuter les quatre notebooks, dans l'ordre, sur les bruts versionnés de `data/raw/` (voir « Reproduire l'analyse »). Ne pas exécuter `scripts/02_fetch_social_spending.py` ni `scripts/03_fetch_gdp_pc.py` : ils réécrivent `data/raw/` avec les données que renvoie Eurostat aujourd'hui, révisées le 09/12/26 (voir ci-dessous). Au 2026-12-10, `scripts/01_fetch_eurostat_youth_unemp.py` redonne un fichier identique octet pour octet à celui versionné.

Pour comparer les sorties de vos notebooks à celles d'un commit de base, depuis la racine du dépôt, après exécution des notebooks : `python tests/comparer_clone_neuf.py HEAD` (code 0 si conforme, 1 sinon ; seules les lignes « Date: » et « Time: » de statsmodels sont admises, voir DEV-025).

### Effet de la révision d'Eurostat du 09/12/26

Le 2026-12-10, un nouveau téléchargement des jeux `spr_exp_type` et `nama_10_pc` affiche `LAST UPDATE` 09/12/26 23:00:00 (au lieu de 26/10/26 23:00:00 et 07/12/26 11:00:00). Les clés (pays, année) sont les mêmes que dans les fichiers de référence ; seules la colonne `LAST UPDATE` et quelques valeurs changent (6 pour `spr_exp_type`, 3 pour `nama_10_pc`).

| Brut `spr_exp_type` (clé : pays, année) | Référence | Révisé |
|---|---|---|
| EA19, 2024 | 29.33 | 29.34 |
| MT, 2020 | 18.56 | 18.62 |
| MT, 2021 | 16.73 | 16.91 |
| MT, 2022 | 14.71 | 14.85 |
| MT, 2023 | 13.23 | 13.36 |
| MT, 2024 | 13.43 | 13.46 |

| Brut `nama_10_pc` (clé : pays, année) | Référence | Révisé |
|---|---|---|
| IS, 2023 | 52145.5 | 51968.8 |
| IS, 2024 | 52379.1 | 52339.3 |
| IS, 2025 | 53013.7 | 53275.8 |

Dans `data/clean/`, une réexécution des notebooks sur ces bruts révisés ne change que 5 valeurs de la colonne `social_spending_pct_gdp` (Malte, 2020 à 2024), présentes dans `merged_dataset.csv` et dans `social_spending_clean.csv`. Les deux autres fichiers de `data/clean/` sont identiques à l'octet : `gdp_pc_clean.csv` ne contient pas l'Islande (ni EA19), et le brut `une_rt_a` n'a pas changé. Deux figures changent (`fig4_scatter_social_unemp.png` et `fig4_residuals.png`) ; les cinq autres sont identiques à l'octet.

| Résultat de `04_regression.ipynb` | Référence (7 décembre) | Après révision |
|---|---|---|
| Coefficient des dépenses sociales (modèle 1) | 0.169626 | 0.169406 |
| p de ce coefficient | 0.419432 | 0.420130 |
| PIB par habitant, par 1 000 SPA (modèle 1) | -0.2630 | -0.2630 |
| p, PIB par habitant (modèle 1) | 0.043034 | 0.043045 |
| PIB par habitant, par 1 000 SPA (modèle 2, effets fixes d'année) | -0.1960 | -0.1959 |
| p, PIB par habitant (modèle 2) | 0.082278 | 0.082286 |
| R² du modèle 1 | 0.1375 | 0.1374 |
| R² du modèle 2 | 0.2381 | 0.2380 |
| Observations | 432 | 432 |

Les conclusions qualitatives du texte d'interprétation sont inchangées : p = 0.420130 pour le coefficient des dépenses sociales, p = 0.043045 pour le PIB par habitant dans le modèle 1 (en dessous de 0.05), p = 0.082286 dans le modèle 2 (au-dessus de 0.05).

### Points d'attention

- **Texte des notebooks.** Le texte Markdown de `04_regression.ipynb` cite les valeurs du 7 décembre (données de référence). Il n'est pas régénéré par l'exécution : sur des données révisées, il diffère des sorties des cellules à partir de la 4e décimale.
- **`outputs/regression_summary.txt`.** Les lignes `Date:` et `Time:` écrites par statsmodels changent à chaque exécution : deux lignes `Date:` et deux lignes `Time:` (une de chaque par modèle). Un `git diff` après exécution les montre même avec les données de référence.
- **Fins de ligne sous Windows.** Les notebooks exécutés sous Windows sont écrits avec des fins de ligne CRLF. Cela ne change rien au contenu ; `.gitattributes` déclare `text=auto eol=lf` pour les fichiers du dépôt.
- **Fins de ligne des bruts.** Les trois bruts ont des fins de ligne CRLF (octets reçus d'Eurostat). `.gitattributes` déclare `data/raw/*.csv -text` pour qu'aucune conversion n'ait lieu et que leurs SHA256 restent ceux de référence. Mesure de la passe 11 : sans cette règle, les fichiers stockés par Git font 44 081, 66 473 et 90 280 octets au lieu de 44 700, 67 381 et 91 325.
- **Environnement testé.** `requirements-freeze.txt` liste les 113 paquets installés par `pip install -r requirements.txt` dans un clone neuf (Python 3.12.10, Windows, 2026-12-10). Les huit lignes de `requirements.txt` sont épinglées (`pandas`, `numpy`, `scipy`, `statsmodels`, `matplotlib`, `seaborn`, `jupyter`, `requests`) ; les autres paquets ne le sont pas et leurs versions peuvent différer d'une installation à l'autre (huit paquets, tous indirects, différaient entre l'environnement de développement et le clone neuf du 2026-12-10). `requirements-freeze.txt` est une référence, pas une source d'installation : il contient des paquets propres à Windows (`colorama`, `pywinpty`) et ne s'installe pas tel quel sous macOS ou Linux.

## Structure du repo

```
eu-youth-unemployment-analysis/
├── README.md
├── LICENSE
├── requirements.txt
├── requirements-freeze.txt       environnement testé le 2026-12-10 (113 paquets)
├── deviations.md                 écarts par rapport au plan initial du projet, avec leurs motifs
├── .gitignore
├── .gitattributes                fins de ligne LF (sauf data/raw/*.csv, laissés tels que reçus)
├── scripts/
│   ├── 01_fetch_eurostat_youth_unemp.py
│   ├── 02_fetch_social_spending.py
│   └── 03_fetch_gdp_pc.py
├── notebooks/
│   ├── 01_data_validation.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_analysis.ipynb
│   └── 04_regression.ipynb
├── tests/
│   └── comparer_clone_neuf.py    compare les sorties des notebooks exécutés à celles d'un commit de base
├── data/
│   ├── raw/                      les trois téléchargements Eurostat non modifiés, versionnés
│   └── clean/
│       ├── youth_unemp_clean.csv
│       ├── social_spending_clean.csv
│       ├── gdp_pc_clean.csv
│       └── merged_dataset.csv
├── outputs/
│   ├── fig1_youth_unemp_trends.png
│   ├── fig2_heatmap.png
│   ├── fig3_bar_last_year.png
│   ├── fig4_scatter_social_unemp.png
│   ├── fig4_residuals.png
│   ├── fig5_boxplot_by_country.png
│   ├── fig7_corr_matrix.png
│   └── regression_summary.txt
├── docs/
│   └── analytical_summary.md
└── registry/
    └── artifacts.md              journal d'exécution des artefacts
```

Les numéros de figures suivent le plan initial du projet : deux fichiers portent le numéro 4 et la figure 6, optionnelle, n'a pas été produite.

## Reproduire l'analyse

Prérequis : git et Python 3.12 (versions testées avec Python 3.12.10).

### Windows (PowerShell)

Si PowerShell bloque `Activate.ps1`, lancer d'abord, dans la même fenêtre : `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` (le réglage disparaît à la fermeture de la fenêtre ; une stratégie de groupe peut l'emporter).

```powershell
git clone https://github.com/jcag-analytics/eu-youth-unemployment-analysis.git
cd eu-youth-unemployment-analysis
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt

# 1. Facultatif et désactivé par défaut : retélécharger les données brutes écrase data/raw/ ; les scripts 02 et 03 renvoient des données révisées le 09/12/26, vos résultats diffèreraient de ceux publiés (voir « Retrouver exactement les résultats publiés »). Pour le faire quand même, retirer le « # » des trois lignes suivantes.
# python scripts\01_fetch_eurostat_youth_unemp.py
# python scripts\02_fetch_social_spending.py
# python scripts\03_fetch_gdp_pc.py

# 2. Exécuter les notebooks dans l'ordre
jupyter nbconvert --to notebook --execute --inplace notebooks\01_data_validation.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks\02_data_cleaning.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks\03_exploratory_analysis.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks\04_regression.ipynb
```

### macOS / Linux

Ces commandes n'ont pas été testées.

```bash
git clone https://github.com/jcag-analytics/eu-youth-unemployment-analysis.git
cd eu-youth-unemployment-analysis
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt

# 1. Facultatif et désactivé par défaut : retélécharger les données brutes écrase data/raw/ ; les scripts 02 et 03 renvoient des données révisées le 09/12/26, vos résultats diffèreraient de ceux publiés (voir « Retrouver exactement les résultats publiés »). Pour le faire quand même, retirer le « # » des trois lignes suivantes.
# python scripts/01_fetch_eurostat_youth_unemp.py
# python scripts/02_fetch_social_spending.py
# python scripts/03_fetch_gdp_pc.py

# 2. Exécuter les notebooks dans l'ordre
jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_validation.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_exploratory_analysis.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/04_regression.ipynb
```

### Environnement testé

Test du 2026-12-07 sous Windows 11 avec Python 3.12.10, sur un clone local et un environnement neuf dont les exécutables ont été appelés sans activation. Les versions de `requirements.txt` sont épinglées ; les dépendances indirectes ne le sont pas, à l'exception de `scipy`. Sous Windows, `nbconvert` affiche deux avertissements qui n'ont pas empêché l'exécution des quatre notebooks : un `RuntimeWarning` de `zmq` à propos de la boucle d'événements Proactor, et un message signalant que le noyau communique en TCP sans chiffrement. Un second test sur clone neuf a été fait le 2026-12-10 (voir « Points d'attention » et `requirements-freeze.txt`).

### Si Eurostat a révisé les données

Eurostat met ses séries à jour. Chaque script compare le fichier téléchargé à l'empreinte SHA256 de référence et affiche un avertissement en cas de différence. Les résultats peuvent alors différer de ceux publiés ici, et l'exécution des notebooks réécrit les fichiers de `data/clean/` et de `outputs/`. Les textes d'interprétation correspondent à l'instantané du 2026-12-07. Pour retrouver exactement les chiffres publiés, voir « Retrouver exactement les résultats publiés » et « Effet de la révision d'Eurostat du 09/12/26 » plus haut.

## Méthodologie

Voir `docs/analytical_summary.md`.

Les notebooks, les scripts et le fichier `.gitignore` citent des règles « R0.x » ; les notebooks et les scripts citent aussi le document de commande (« project order » dans les scripts). Ces termes sont définis dans `deviations.md`.

## Auteur

Jean-Charles Adriaenssens-Gardes

- LinkedIn : <https://www.linkedin.com/in/jean-charles-adriaenssens-gardes/>
- GitHub : <https://github.com/jcag-analytics>

## Licence

MIT, voir `LICENSE`. La licence couvre le code et les textes de ce projet ; les données Eurostat restent soumises à leurs propres conditions de réutilisation, rappelées ci-dessus.
