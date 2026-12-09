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
- **Taille mesurée** : 203 406 octets pour les trois fichiers bruts (non versionnés) et 31 043 octets pour les quatre fichiers nettoyés (versionnés).

**Réutilisation des données.** Source : Eurostat, jeux `une_rt_a`, `spr_exp_type` et `nama_10_pc`, consultés le 2026-12-07. Les données ont été modifiées par ce projet : filtrées sur l'UE-27 et la période, renommées et fusionnées. Eurostat n'est pas responsable de ces modifications ni des analyses qui en sont tirées. Conditions de réutilisation : <https://ec.europa.eu/eurostat/help/copyright-notice>.

## Structure du repo

```
eu-youth-unemployment-analysis/
├── README.md
├── LICENSE
├── requirements.txt
├── deviations.md                 écarts par rapport au plan initial du projet, avec leurs motifs
├── .gitignore
├── .gitattributes                fins de ligne LF
├── scripts/
│   ├── 01_fetch_eurostat_youth_unemp.py
│   ├── 02_fetch_social_spending.py
│   └── 03_fetch_gdp_pc.py
├── notebooks/
│   ├── 01_data_validation.ipynb
│   ├── 02_data_cleaning.ipynb
│   ├── 03_exploratory_analysis.ipynb
│   └── 04_regression.ipynb
├── data/
│   ├── raw/                      ignoré par git, rempli par les scripts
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

# 1. Récupérer les données brutes
python scripts\01_fetch_eurostat_youth_unemp.py
python scripts\02_fetch_social_spending.py
python scripts\03_fetch_gdp_pc.py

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

python scripts/01_fetch_eurostat_youth_unemp.py
python scripts/02_fetch_social_spending.py
python scripts/03_fetch_gdp_pc.py

jupyter nbconvert --to notebook --execute --inplace notebooks/01_data_validation.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/02_data_cleaning.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/03_exploratory_analysis.ipynb
jupyter nbconvert --to notebook --execute --inplace notebooks/04_regression.ipynb
```

### Environnement testé

Test du 2026-12-07 sous Windows 11 avec Python 3.12.10, sur un clone local et un environnement neuf dont les exécutables ont été appelés sans activation. Les versions de `requirements.txt` sont épinglées ; les dépendances indirectes ne le sont pas, à l'exception de `scipy`. Sous Windows, `nbconvert` affiche deux avertissements qui n'ont pas empêché l'exécution des quatre notebooks : un `RuntimeWarning` de `zmq` à propos de la boucle d'événements Proactor, et un message signalant que le noyau communique en TCP sans chiffrement.

### Si Eurostat a révisé les données

Eurostat met ses séries à jour. Chaque script compare le fichier téléchargé à l'empreinte SHA256 de référence et affiche un avertissement en cas de différence. Les résultats peuvent alors différer de ceux publiés ici, et l'exécution des notebooks réécrit les fichiers de `data/clean/` et de `outputs/`. Les textes d'interprétation correspondent à l'instantané du 2026-12-07.

## Méthodologie

Voir `docs/analytical_summary.md`.

Les notebooks, les scripts et le fichier `.gitignore` citent des règles « R0.x » ; les notebooks et les scripts citent aussi le document de commande (« project order » dans les scripts). Ces termes sont définis dans `deviations.md`.

## Auteur

Jean-Charles Adriaenssens-Gardes

- LinkedIn : <https://www.linkedin.com/in/jean-charles-adriaenssens-gardes/>
- GitHub : <https://github.com/jcag-analytics>

## Licence

MIT, voir `LICENSE`. La licence couvre le code et les textes de ce projet ; les données Eurostat restent soumises à leurs propres conditions de réutilisation, rappelées ci-dessus.
