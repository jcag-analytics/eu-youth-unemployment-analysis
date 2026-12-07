# Synthèse analytique — chômage des jeunes dans l'UE-27

## 1. Contexte et question

Ce projet décrit le taux de chômage des 15-24 ans dans les 27 pays de l'Union européenne et examine s'il est associé à deux grandeurs macroéconomiques : le niveau des dépenses de protection sociale, rapporté au PIB, et le PIB par habitant en standards de pouvoir d'achat (SPA).

L'objectif est descriptif. Aucun des résultats ci-dessous n'identifie un effet causal.

## 2. Données

| Variable | Jeu Eurostat et série | Unité | Période retenue |
|---|---|---|---|
| `youth_unemp_rate` | `une_rt_a`, `A.Y15-24.PC_ACT.T.` | % de la population active de 15-24 ans | 2009-2025 |
| `social_spending_pct_gdp` | `spr_exp_type`, `A.TOTAL.PC_GDP.` | % du PIB | 2009-2024 |
| `gdp_per_capita_ppa` | `nama_10_pc`, `A.CP_PPS_EU27_2020_HAB.B1GQ.` | SPA par habitant, prix courants | 2009-2025 |

Récupération le 2026-12-07 par l'API SDMX d'Eurostat. Les empreintes SHA256 de référence figurent dans les scripts et dans `registry/artifacts.md`.

Deux choix s'écartent du plan initial du projet (détails dans `deviations.md`) :

- **La période commence en 2009** et non en 2000 : la série `une_rt_a` ne contient les 27 pays qu'à partir de cette année. La série historique n'a pas été raccordée, les deux séries différant sur leurs années communes.
- **`spr_exp_type` remplace `spr_exp_sum`**, qui n'est plus diffusé par Eurostat.

## 3. Préparation

1. **Validation** (`notebooks/01_data_validation.ipynb`) : contrôle des types, des doublons, des codes géographiques, des bornes des taux et de la couverture par année.
2. **Nettoyage** (`notebooks/02_data_cleaning.ipynb`) : filtre sur l'UE-27 puis sur la période. Pour le chômage, on passe de 618 lignes brutes à 469 pour l'UE-27, puis à 459 sur 2009-2025.
3. **Fusion** sur le couple (pays, année) : 432 observations de 2009 à 2024. Les 27 observations de chômage de 2025 n'ont pas de correspondance, les dépenses sociales s'arrêtant en 2024.

Aucune valeur n'est imputée. Les observations portant un marqueur Eurostat (rupture de série, définition différente, valeur provisoire) sont conservées.

## 4. Méthode

Deux modèles par moindres carrés ordinaires, sur les 432 observations :

- **Modèle 1**, résultat demandé : chômage des jeunes = constante + dépenses sociales + PIB par habitant.
- **Modèle 2**, complément : le même, avec 15 indicatrices d'année, l'année 2009 servant de référence.

Les observations d'un même pays étant dépendantes, les erreurs standard sont **groupées par pays** (27 groupes), avec la correction de petit échantillon de `statsmodels`. Les p-values et les intervalles à 95 % utilisent une **loi de Student à 26 degrés de liberté**.

## 5. Résultats

Tous les nombres de cette section proviennent des sorties de `notebooks/04_regression.ipynb`.

### 5.1 Coefficients

| Modèle | Variable | Coefficient | Erreur standard | p-value | IC95 |
|---|---|---|---|---|---|
| 1 | Dépenses sociales | 0.169626 | 0.206754 | 0.419432 | de -0.255363 à 0.594616 |
| 1 | PIB par habitant | -0.000263 | 0.000124 | 0.043034 | de -0.000517 à -0.000009 |
| 2 | Dépenses sociales | 0.119577 | 0.209537 | 0.573122 | de -0.311133 à 0.550287 |
| 2 | PIB par habitant | -0.000196 | 0.000108 | 0.082278 | de -0.000419 à 0.000027 |

Le coefficient du PIB est exprimé pour une SPA de plus. Pour 1 000 SPA, il vaut -0.2630 point dans le modèle 1 et -0.1960 point dans le modèle 2.

### 5.2 Ajustement et tests d'ensemble

| | Modèle 1 | Modèle 2 |
|---|---|---|
| R² | 0.1375 | 0.2381 |
| R² ajusté | 0.1334 | 0.2068 |
| Statistique F | 2.265 | 17.018 |
| p-value du test F | 0.12390 | 5.69e-10 |
| Hypothèse testée | les 2 coefficients hors constante sont nuls | les 17 coefficients hors constante sont nuls |

Les deux tests F portent sur des ensembles de coefficients différents et ne se comparent pas.

### 5.3 Lecture

**Dépenses de protection sociale.** Dans les deux modèles, l'intervalle de confiance couvre des valeurs négatives comme positives : les données ne permettent pas de conclure à une association, dans un sens ou dans l'autre. Elles ne démontrent pas non plus son absence. Les résultats ne permettent pas de conclure à une baisse du chômage associée à une hausse des dépenses, l'intervalle de confiance contenant des valeurs négatives et positives.

**PIB par habitant.** Le modèle 1 estime une association négative, avec une p-value proche du seuil de 5 %. Trois éléments invitent à ne pas la tenir pour établie : le test d'ensemble du modèle 1 a une p-value de 0.12390 ; avec les indicatrices d'année, la p-value du PIB passe à 0.082278 ; le nombre de groupes est modeste.

**Effet du groupement.** Avec des erreurs classiques, l'erreur standard des dépenses sociales serait de 0.076035 au lieu de 0.206754, et la p-value de 0.026205 au lieu de 0.419432. Ignorer la dépendance au sein des pays aurait conduit à une conclusion différente.

**Effets d'année.** Par rapport à 2009, les coefficients annuels vont de -4.57 points (2019) à 5.70 points (2013).

## 6. Diagnostics

| Diagnostic | Modèle 1 | Modèle 2 |
|---|---|---|
| Breusch-Pagan, p-value | 0.083770 | 0.000631 |
| Durbin-Watson, panel empilé | 0.125 | 0.105 |
| Autocorrélation d'ordre 1 des résidus, intra-pays | 0.953 | 0.962 |
| Part de la variance des résidus due aux moyennes par pays | 69.2% | 77.5% |

- L'homoscédasticité n'est pas rejetée au seuil de 5 % pour le modèle 1 ; elle l'est pour le modèle 2.
- Les résidus d'un pays sont très persistants d'une année à l'autre.
- Des différences durables entre pays forment l'essentiel de ce que les modèles n'expliquent pas.
- Le graphique `outputs/fig4_residuals.png` montre une structure nette : la forme linéaire est mal adaptée à une partie des observations.

`statsmodels` signale aussi un nombre de conditionnement élevé (1.45e+05 pour le modèle 1). Les deux variables explicatives ont des échelles très différentes ; aucun diagnostic de colinéarité séparé n'a été mené.

## 7. Limites

1. **Corrélation n'est pas causalité.** Les coefficients décrivent des associations.
2. **Endogénéité probable.** Les dépenses sociales peuvent réagir au chômage autant que l'influencer. Étant exprimées en % du PIB, elles augmentent aussi mécaniquement quand le PIB baisse, à dépenses égales.
3. **27 groupes est un nombre modeste.** L'approximation sur laquelle reposent les erreurs groupées s'améliore avec le nombre de groupes ; ici les p-values et les intervalles sont approximatifs.
4. **R² faible** (0.1375 et 0.2381) : la plus grande partie de la variation reste inexpliquée.
5. **Durbin-Watson très bas** (0.125 et 0.105). Calculé sur des pays mis bout à bout, il mêle les passages d'un pays au suivant ; l'autocorrélation intra-pays conduit au même constat de forte persistance.
6. **Pas d'effets fixes par pays**, alors que les différences entre pays dominent les résidus.
7. **Variables omises** : structure du marché du travail, système éducatif et apprentissage, démographie, cycle économique propre à chaque pays.
8. **Période.** Elle commence en 2009, sans point de comparaison antérieur à la crise, et mêle des phases économiques très différentes.
9. **PIB par habitant à prix courants** : sa hausse mêle croissance réelle et inflation. Les indicatrices d'année n'absorbent que la part commune à tous les pays.
10. **Irlande et Luxembourg.** Les 26 observations dont la valeur ajustée par le modèle 1 est inférieure à 15 sont toutes les leurs, et leurs 26 résidus sont positifs. Eurostat explique en partie le niveau élevé de leur PIB par habitant : au Luxembourg, par le grand nombre de non-résidents qui y travaillent et contribuent au PIB sans faire partie de la population résidente ; en Irlande, par de grandes multinationales détenant de la propriété intellectuelle, une large part des revenus correspondants revenant à leurs propriétaires à l'étranger. Nous en déduisons que, pour ces deux pays, le PIB par habitant mesure mal les ressources des résidents.
    Source : Eurostat, *Statistics Explained*, « GDP per capita, consumption per capita and price level indices » (données du 17 juin 2026), <https://ec.europa.eu/eurostat/statistics-explained/index.php?title=GDP_per_capita,_consumption_per_capita_and_price_level_indices>, page consultée le 2026-12-07.
11. **Comparabilité des données** : ruptures de série, définition différente pour l'Espagne et la France depuis 2021 sur le chômage, valeurs provisoires susceptibles d'être révisées.

## 8. Extensions possibles

Ces analyses n'ont **pas** été réalisées :

- **Réestimer sans l'Irlande et le Luxembourg**, pour mesurer la dépendance du coefficient du PIB à ces deux pays.
- **Ajouter des effets fixes par pays**, pour n'exploiter que les évolutions à l'intérieur de chaque pays.

## 9. Traçabilité

- `registry/artifacts.md` : pour chaque artefact, entrées, sorties, empreintes, commande et date d'exécution.
- `deviations.md` : chaque écart par rapport au plan initial du projet, avec son motif.
