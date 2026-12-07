# Écarts par rapport au plan initial

Le projet est conduit en 11 étapes verrouillées (G0 à G10), chacune validée avant la suivante.
« Autorisé » signifie validé par l'auteur avant exécution ; seule exception : DEV-012, validé au point
de contrôle de G6, après réalisation. Dans ce fichier et dans les notebooks, « le document » désigne le
document de commande, qui fixe le plan initial. L'agent désigne l'exécutant des étapes, l'assistant de
programmation Claude Code (Anthropic) ; le commanditaire désigne l'auteur, qui rédige le document,
valide chaque étape et décide des écarts.

Règles citées, reprises du texte du document (les coupes sont marquées « (…) ») :

- **R0.2** : « Reproductibilité stricte. Chaque artefact (notebook, script, dataset nettoyé, figure) doit pouvoir être régénéré par un tiers qui clone le repo. (…) Paths relatifs partout (…) »
- **R0.4** : « Shapes et types vérifiés après chaque opération structurante. Après chaque chargement, merge, filtre, transformation, le code affiche df.shape, df.dtypes, df.head(3), df.isnull().sum(). (…) »
- **R0.5** : « Plausibilité des données. Une donnée aberrante (taux de chômage > 100%, année dans le futur, pays inconnu dans la nomenclature) déclenche un stop. L'agent documente, propose une décision (filtrer / imputer / corriger), et attend l'autorisation. »
- **R0.6** : « Pas d'importation de données non sourcées. Chaque dataset chargé porte dans le code un commentaire : URL de l'API Eurostat, date de récupération, hash SHA256 du fichier brut (…). Si la donnée change entre deux runs (Eurostat met à jour), le hash change, l'agent le voit et avertit. »
- **R0.7** : « Stop sur échec de gate. (…) l'agent s'arrête, présente le problème, et attend la décision du commanditaire. Il ne passe pas à la gate suivante et ne « triche » pas en réduisant le périmètre pour contourner. »
- **R0.9** : « Interdiction des dépendances inutiles. Chaque import dans requirements.txt doit être utilisé effectivement dans le code. (…) »
- **R0.11** : « Interdiction de committer des données volumineuses. data/raw/ et data/clean/ sont dans .gitignore SAUF si les fichiers font < 10 Mo et sont utiles au tiers (…) »
- **R0.12** : « Interdiction d'exposer un secret. Aucun token API, aucun chemin personnel absolu, aucune clé GitHub dans le code ni dans l'historique git. (…) »

## DEV-001 — Versions (G0, 2026-12-07 07:27 Europe/Paris) — autorisé (« Option B »)
| Paquet | Document | Retenu |
|---|---|---|
| pandas | 2.2.0 | 2.2.3 |
| statsmodels | 0.14.1 | 0.14.6 |
| scipy | non piné | 1.16.3 (contrainte, non importé directement) |

Motif : avec les versions du document, pip résolvait scipy 1.16.3 et `import statsmodels.api`
échouait (ImportError sur `_lazywhere`). pandas 2.2.0 écrivait en outre un warning pyarrow
contenant un chemin personnel dans les sorties de notebook (R0.2, R0.12).

## DEV-002 — .gitattributes ajouté (G0) — autorisé
Fins de ligne LF imposées pour que les SHA256 soient stables entre copie de travail et clone
(git avait core.autocrlf=true).
À appliquer en G3-G7 : écrire les CSV avec `lineterminator="\n"` et les fichiers texte avec
`newline="\n"`, sinon Windows produit du CRLF et le hash local diffère de celui du clone.
Constaté en G2 : nbconvert écrit aussi les notebooks en CRLF sous Windows ; ils sont
normalisés en LF après chaque exécution, avant calcul du hash.

## DEV-003 — data/clean/*.csv versionné (G0) — exigé par R0.11 et le plan initial
Condition : chaque fichier < 10 Mo (à vérifier avant chaque git add). data/raw/*.csv reste ignoré.

## DEV-004 — Quatre notebooks (le plan initial en annonce 3)
Les gates G2, G3, G6, G7, G9 et la checklist finale en exigent 4 ; R0.7 interdit de réduire le périmètre.

## DEV-005 — `%matplotlib inline` requis (à appliquer en G6 et G7) — autorisé (validation G0)
Avec matplotlib 3.8.0, matplotlib-inline 0.2.2 et ipython 9.19.1, `plt.show()` ne produisait que
du texte. Avec la ligne magique, la sortie contient bien image/png (testé en G0).

## DEV-006 — Clé de l'URL API corrigée (G1) — autorisé
Document : `A.PC.TOTAL.Y15-24.T.` (HTTP 400, INVALID_QUERY_NB_FILTERS).
Retenu : `A.Y15-24.PC_ACT.T.` (ordre freq.age.unit.sex.geo ; PC_ACT = % de la population active).

## DEV-007 — Période d'analyse 2009-2025 au lieu de 2000-2025 (G1, 2026-12-07 11:54 Europe/Paris) — autorisé (« Option A »)
`une_rt_a` ne couvre les 27 pays qu'à partir de 2009 (avant : FR dès 2003, SE dès 2005 seulement).
Options écartées : raccord avec `une_rt_a_h` (rupture : écart absolu jusqu'à 6,0 points sur la
période commune) ; `une_rt_a_h` seule (s'arrête en 2020).
Conséquences : aucun point de comparaison avant la crise de 2008. Le fichier brut garde tout ce que
renvoie l'API ; les 10 valeurs UE-27 antérieures à 2009 seront exclues en G3. README, titres et
résumé analytique indiqueront 2009-2025.

## DEV-008 — Script de collecte différent du modèle du document (G1)
- `requests` au lieu de `pandas.read_csv(URL)` (R0.9 : la dépendance est réellement utilisée).
- Octets bruts de la réponse enregistrés tels quels, au lieu d'une réécriture par `to_csv`.
- Chemins ancrés sur la racine du repo ; SHA256 complet au lieu des 16 premiers caractères.
- Alerte si le SHA256 diffère de la référence (R0.6). Le fichier local est alors remplacé.

## DEV-009 — `spr_exp_sum` remplacé par `spr_exp_type` (G4, 2026-12-07 12:14 Europe/Paris) — autorisé (« A »)
`spr_exp_sum` : HTTP 404 « not available for dissemination », absent du catalogue Eurostat.
Retenu : `spr_exp_type`, clé `A.TOTAL.PC_GDP.` (dépenses totales de protection sociale, % du PIB).
Écartés : `spr_exp_func` (prestations seules ; 2025 entièrement estimé) ; `gov_10a_exp` GF10
(administrations publiques seules, autre concept) ; `tps00098` (mêmes valeurs mais depuis 2013).
Conséquence : la série s'arrête en 2024 ; le merge (G5) portera sur 2009-2024.

## DEV-010 — Série du PIB par habitant précisée (G4) — autorisé (« PIB OK »)
Le document ne donne ni unité ni agrégat. Retenu : `nama_10_pc`, clé `A.CP_PPS_EU27_2020_HAB.B1GQ.`
(PIB par habitant en standards de pouvoir d'achat, prix courants). Seule cette série est téléchargée.
Limite à reprendre en G7 : à prix courants, la série mêle croissance réelle et inflation.

## DEV-011 — Choix des figures (G6) — propositions autorisées
- Figures sur le chômage seul : `youth_unemp_clean.csv` (2009-2025). Figures croisées :
  `merged_dataset.csv` (2009-2024). Le document chargeait uniquement le dataset fusionné.
- Figures 1 à 5 et 7 ; la figure 6 (optionnelle) n'est pas produite, la figure des résidus (G7)
  portant le total à 7.
- Légende des sources : `spr_exp_type` au lieu de `spr_exp_sum` (DEV-009).

## DEV-012 — Précisions de réalisation (G6) — autorisé (validation G6)
- Figure enregistrée avant `plt.show()` : l'ordre inverse produit un fichier vide.
- Groupes de la figure 4 : sous-régions M49 de l'ONU (page lue le 2026-12-07) ; Chypre, classée en
  Asie occidentale par M49, rattachée au groupe Sud par choix du projet.
- Palette catégorielle testée pour le daltonisme au lieu de `tab10` (cité en exemple par le document) ;
  YlOrRd conservée pour la figure 2.
- Réserve à la validation : la norme M49 est citée avec la page de l'ONU ouverte en session ;
  Chypre au Sud est une décision du projet.
- Légende des figures 1, 2, 3 et 5 limitée à `une_rt_a` (demande à la validation G6).

## DEV-013 — Spécification de la régression (G7) — demandé au lancement de G7
- Modèle 1 : celui du code du document (résultat demandé). Modèle 2 : ajout d'indicatrices d'année.
- Erreurs standard groupées par pays dans les deux (27 groupes, loi de Student à 26 degrés de liberté).
- La phrase d'interprétation modèle du document n'est pas reprise : l'interprétation suit les résultats.
- Ajouts : comparaison avec les erreurs classiques, autocorrélation et variance intra/inter-pays des
  résidus, identification des observations à faible valeur ajustée.
- Irlande et Luxembourg cités avec une page Eurostat ouverte et lue le 2026-12-07.

## DEV-014 — README différent du modèle du document (G8) — demandé au lancement de G8
- Arborescence tirée de l'état réel du repo ; période 2009-2024 pour le jeu fusionné ; `spr_exp_type` ;
  taille des données mesurée ; commandes Windows PowerShell, puis macOS/Linux (non testées).
- Aucun email affiché ; liens LinkedIn et GitHub ; fichier `LICENSE` (MIT) ajouté.
- Ajout : mentions de réutilisation Eurostat (source, modifications, non-responsabilité), d'après la
  notice <https://ec.europa.eu/eurostat/help/copyright-notice> lue le 2026-12-07.

## DEV-015 — Message du commit G8 inexact — signalé à la validation de G8
- Le commit `4184f94` s'intitule « G8: README + analytical summary + docstrings », mais aucune docstring
  n'y a été modifiée : les en-têtes des scripts étaient déjà en place.
- L'historique n'est pas réécrit.

## DEV-016 — Retouches demandées à la validation de G8
- Figure 4 (nuage de points) : légende limitée à `une_rt_a` et `spr_exp_type` ; aucune des 432
  observations tracées n'avait été écartée faute de PIB (vérifié).
- README et synthèse : « la commande » remplacé par « le plan initial du projet » ; phrase sur l'exemple
  d'interprétation remplacée.
- README : ligne ajoutée pour le cas où PowerShell bloque `Activate.ps1`.


## DEV-017 — `audit/` ajouté au `.gitignore` — autorisé avant G9
- Dossier local de journaux (installation, exécution), jamais suivi par git ; ils peuvent contenir des
  chemins personnels. Les fichiers restent sur le poste.
- Avant le commit : aucun fichier suivi ne renvoie vers ce dossier.

## DEV-018 — Procédure du test à blanc (G9) — plan accepté à la validation de G8
- Dossier neuf dans le dossier Temp de Windows (le document indiquait `/tmp/p2_cleanroom`).
- Aucune suppression : le `rm -rf` du document contredit la règle sur les suppressions hors du projet.
  Le dossier a été supprimé par l'auteur après la validation de G9 (absence vérifiée le 2026-12-07).
- `.venv_clean` placé à côté du clone ; exécutables appelés directement, sans activation (PATH inchangé).
- Cache `pip` vide et dossiers de configuration IPython, Jupyter et matplotlib neufs, pour ce test.
- Constat : l'environnement de développement a `pip` 26.3, mis à jour dans `.venv` pendant G0 ; un
  environnement neuf garde `pip` 25.0.1. `pip` n'est pas épinglé dans `requirements.txt`.
- Constat : `nbconvert` affiche sous Windows deux avertissements en console (zmq Proactor ; noyau en TCP
  non chiffré). Les gates précédentes ne les signalaient pas : la console n'était filtrée que sur les erreurs.

## DEV-019 — Dépôt GitHub publié d'abord en privé, pour relecture avant visibilité publique (G10) — autorisé
- Écart : le plan initial prévoyait une publication publique directe du dépôt GitHub. Le dépôt a été publié
  en privé d'abord, pour permettre au commanditaire de vérifier visuellement le rendu (README, notebooks,
  figures, historique) avant toute mise à disposition publique.
- Impact : aucun sur le code, les données, les résultats ni les empreintes. Étape de validation
  supplémentaire, sans effet sur le contenu livré.
- Autorisé par : le commanditaire, lors de l'échange de validation du 2026-12-07.

## DEV-020 — Suppression d'un dossier temporaire hors projet par rm -rf, lors du test de clonage (G10) — autorisé
- Écart : le plan initial interdit l'usage de rm -rf hors du dossier du projet. La commande a été exécutée à l'étape 4 de G10d pour
  supprimer le dossier temporaire créé dans %TEMP% pour le test de clonage (clone_test_20261207_165015),
  immédiatement après vérification du contenu.
- Impact : aucun sur le code, les données, les résultats ni les empreintes. Suppression ciblée d'un dossier
  créé hors du projet pour ce test, ne touchant à aucun fichier versionné.
- Autorisé par : le commanditaire, lors de la préparation de G10d, 2026-12-07.

## DEV-021 — Contrôle R0.12 incomplet avant les push de G10c et G10d, repassé après coup (G10) — constaté par l'agent, consigné après coup, validé par le commanditaire le 2026-12-07
- Écart : R0.12 demande de lancer la commande `git log -p | grep -i -E "token|key|password|secret"` avant
  chaque push. Avant les push de G10c et G10d, l'agent n'a contrôlé que les lignes ajoutées, sans le motif
  `key`. L'écart a été signalé par l'agent lui-même.
- Push de G10b : le contrôle avait été fait à l'étape précédente, G10a (2026-12-07 14:00, environ 2 h 30 avant
  le push réussi, sans nouveau commit entre-temps), par un script cherchant les mêmes mots sur tout
  l'historique, et non par la commande littérale.
- Rattrapage : le 2026-12-07, avant la bascule en public, la commande complète a été lancée sur les
  23 commits : 26 lignes, dont 11 faux positifs connus et 15 images encodées, aucun jeton de format connu.
- Impact : aucun sur le code, les données, les résultats ni les empreintes ; aucun secret trouvé.
