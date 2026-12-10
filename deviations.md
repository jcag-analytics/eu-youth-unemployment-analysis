# Écarts par rapport au plan initial

Le projet est conduit en 11 étapes verrouillées (G0 à G10), chacune validée avant la suivante.
« Autorisé » signifie validé par l'auteur avant exécution ; seule exception : DEV-012, validé au point
de contrôle de G6, après réalisation. Dans ce fichier et dans les notebooks, « le document » désigne le
document de commande, qui fixe le plan initial. Dans les scripts, rédigés en anglais, « project order »
désigne ce même document. L'agent désigne l'exécutant des étapes, l'assistant de
programmation Claude Code (Anthropic) ; le commanditaire désigne l'auteur, qui rédige le document,
valide chaque étape et décide des écarts.

Règles citées, reprises du texte du document (les coupes sont marquées « (…) ») :

- **R0.2** : « Reproductibilité stricte. Chaque artefact (notebook, script, dataset nettoyé, figure) doit pouvoir être régénéré par un tiers qui clone le repo. (…) Paths relatifs partout (…) »
- **R0.3** : « Pas de valeur hardcodée non documentée. Un 0.05 dans le code sans commentaire = refusé. Un seuil, un bornage, une liste d'années, une liste de pays : toujours une constante nommée avec un commentaire qui explique pourquoi cette valeur. »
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
(Mise à jour : ce point est remplacé par DEV-024 ; les trois bruts de data/raw/ sont versionnés, voir DEV-024.)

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

## DEV-022 — R0.3 : mise en conformité du code après G9 (G10, 2026-12-07) — autorisé
- Écart : à la relecture du commit ded5bb1, avant la publication en public, des valeurs étaient écrites dans le
  code sans respecter R0.3, alors que les étapes précédentes avaient été validées.
- Hors règle, sans constante nommée ou sans commentaire : effectif de 27 pays (notebooks 02 et 03) ; pays et
  années d'une note de figure et liste des groupes de la figure 4 (notebook 03) ; unité de 1 000 SPA et période
  d'une légende (notebook 04) ; valeurs de mise en forme et d'affichage ; délai réseau et nombre de lignes
  affichées (scripts).
- Corrigé dans le code : constantes nommées et commentées (N_COUNTRIES, FLAG_D_COUNTRIES, FLAG_D_YEARS,
  PPS_UNIT), commentaire sur la liste GROUPS, période de la légende calculée depuis les données. N_COUNTRIES est
  écrit en dur pour que les contrôles restent indépendants des données contrôlées.
- Documenté sans changer le code : mise en forme, précisions d'affichage et cas voisins, par un commentaire par
  groupe de valeurs, marqué « # R0.3 : ». Dans ces cas il n'y a pas de constante nommée : c'est la lecture
  retenue de la règle. Plusieurs motifs ont été rédigés après coup ; le délai de 120 s n'a pas été mesuré.
- Complété après relecture des cellules sans marqueur : le réglage CLUSTER (erreurs groupées par pays, loi de
  Student) du notebook 04 a reçu un commentaire qui renvoie à la synthèse, § 4.
- Documentation : la phrase du README sur les règles et l'en-tête de ce fichier citent désormais les scripts ;
  R0.3 est ajoutée à la liste des règles.
- Vérification (2026-12-07) : les 4 notebooks ont été réexécutés, puis le notebook 04 une seconde fois après le
  commentaire de CLUSTER. Hors heure d'exécution écrite par statsmodels, les textes et images affichés sont
  identiques à ceux du commit ded5bb1 ; les 4 CSV nettoyés et les 7 PNG sont identiques octet pour octet. Le
  fichier regression_summary.txt régénéré ne différait que par l'heure ; la version de ded5bb1 est conservée. Le
  notebook 04 affiche donc deux heures (17:54:09 et 17:54:10, cellules 3 et 5) différentes de celle du fichier
  (12:47:59). Les scripts n'ont reçu que des commentaires et n'ont pas été relancés à cette occasion.
- Couverture par les commandes publiées : les commandes 1 à 3 vérifient la forme du code (formes corrigées absentes,
  marqueur « R0.3 » dans les cellules concernées, étendue des cellules modifiées par rapport à ded5bb1, scripts à
  l'arbre syntaxique inchangé) ; elles ne montrent pas que le code modifié produit les mêmes résultats. La commande 4
  du registre, lancée avant toute réexécution, vérifie que les 4 CSV nettoyés, les 7 PNG et le résumé de régression
  publiés correspondent aux empreintes du registre, qui sont pour ces fichiers les mêmes qu'à ded5bb1 ; elle ne montre
  pas non plus que le code modifié les reproduit. La commande 5 compare les sorties enregistrées dans les 4 notebooks
  à celles de ded5bb1 : textes et images identiques, hors l'heure d'exécution écrite par statsmodels ; elle ne montre
  pas qu'une réexécution du code les redonne. La reproduction des CSV et des PNG (identiques ; le fichier
  regression_summary.txt régénéré ne différait que par l'heure) a été contrôlée à la réexécution et n'est couverte par
  aucune commande publiée. La reproduction par un tiers est l'objet du test sur clone neuf (ARTIFACT-013), non exécuté
  à la date de ce commit.
- Impact : arbre syntaxique modifié dans 14 cellules de code des notebooks 02 (5), 03 (5) et 04 (4), après
  le test à blanc de G9 (voir ARTIFACT-010) ; dans le notebook 01 et dans les 3 scripts, seuls des
  commentaires sont ajoutés (commande 3 : « scripts au code différent : aucun », aucune cellule du
  notebook 01 au code différent). « Code modifié » s'entend au sens de la commande 3 : arbre syntaxique
  différent, commentaires exclus. Le test sur clone neuf de ce code (ARTIFACT-013, fiche à créer à son
  exécution) n'est pas encore exécuté à la date de ce commit. Empreintes mises à jour dans le registre ;
  sorties affichées, CSV et PNG : voir la puce « Vérification ».

### Commandes de vérification
Depuis la racine d'un clone, dans un shell POSIX (Git Bash sous Windows), avec Python 3.12 ; bibliothèque
standard seule. L'historique doit contenir ded5bb1. La revérification des empreintes du registre (commande 4) est décrite en
tête de `registry/artifacts.md`.

**1. Formes corrigées (anciennes écritures).** Attendu : aucune ligne, code retour 1.

```bash
git grep -n -E '== 27|\} / 27|attendu 27|27 pays attendus|des 27 pays : (maximum )?\{|ES et FR : définition|1000 \* |année, 2009-2024\.' -- 'notebooks/*.ipynb' 'scripts/*.py'
```

Limite : ne cherche que les formes qui ont été corrigées ; ne prouve pas l'absence d'autres valeurs.

**2. Cellules chiffrées sans marqueur.** Attendu : « 36 cellules chiffrées, 16 sans marqueur », puis
« conforme à la liste d'exceptions : True », code retour 0.

```bash
python -X utf8 - <<'EOF'
import glob, json, os, re, sys
EXCEPTIONS = {"01": [1, 3, 4, 5, 6, 7, 8], "02": [3, 7, 8, 9, 12, 13, 14, 16], "04": [7]}
found, total = {}, 0
for path in sorted(glob.glob("notebooks/*.ipynb")):
    for cell in json.load(open(path, encoding="utf-8"))["cells"]:
        code = "".join(cell["source"])
        if cell["cell_type"] != "code" or not re.search(r"\d|white|red", re.sub(r"(?m)^\s*#.*$", "", code)):
            continue
        total += 1
        if "# R0.3 :" not in code:
            found.setdefault(os.path.basename(path)[:2], []).append(cell["execution_count"])
print(f"{total} cellules chiffrées, {sum(map(len, found.values()))} sans marqueur : {found}")
print("conforme à la liste d'exceptions :", found == EXCEPTIONS)
sys.exit(0 if found == EXCEPTIONS else 1)
EOF
```

Limite : contrôle au niveau de la cellule. Une valeur ajoutée dans une cellule déjà marquée ou déjà en exception
n'est pas détectée. Ne voit ni les listes sans chiffre ni les scripts, et ne juge pas les commentaires.

Exceptions (notebook, cellule) et justification :

Chiffres dits structurels : ils ne sont pas des valeurs de paramètre, et le tableau ci-dessous ne les répète pas
cellule par cellule. Ce sont : les noms qui contiennent un chiffre (EU27, EA21, EU27_2020, sha256, SHA256, model1,
model2, utf-8) ; les numéros de règles et les libellés (« R0.4 », « R0.5 », « R0.6 », « UE-27 ») ; les comparaisons à
0 ou à 1 (== 0, > 0, == 1) ; l'argument axis=1 ; le « + 1 » d'un décompte inclusif ; validate="1:1". Le tableau donne,
cellule par cellule, ce qui s'y ajoute.

| Cellule | Pourquoi elle est conforme |
|---|---|
| 01 [1] | Listes, bornes et période en constantes commentées ; empreinte de référence donnée avec sa source en tête de cellule (R0.6). |
| 01 [3] | Seul chiffre : axis=1 (structurel) ; noms de colonnes. |
| 01 [4] | Noms de colonnes ; 1 (modalité unique) et 0 (aucun doublon) structurels. |
| 01 [5] | Seulement les listes nommées de 01 [1] ; « UE-27 » est un libellé. |
| 01 [6] | Bornes et période nommées ; 0 structurel. |
| 01 [7] | Période nommée ; + 1 d'un décompte inclusif. |
| 01 [8] | Période nommée ; « UE-27 » est un libellé. |
| 02 [3] | Liste EU27 et constante N_COUNTRIES. |
| 02 [7] | Constantes nommées ; 0 structurels. |
| 02 [8] | Chiffres dans des noms (sha256) ; fin de ligne commentée (DEV-002). |
| 02 [9] | Listes de codes commentées ; bornes reçues en paramètres, définies et commentées en 02 [10] et [11]. |
| 02 [12] | Empreintes de référence, données avec leurs sources en commentaire (R0.6). |
| 02 [13] | 0 structurel ; noms de colonnes. |
| 02 [14] | N_COUNTRIES ; validate="1:1" commenté ; 0 structurel. |
| 02 [16] | Chiffres dans des noms (sha256) ; noms de colonnes et chemin. |
| 04 [7] | Libellés « MODELE 1 » et « MODELE 2 » ; > 0 structurel ; fin de ligne commentée. |

**3. Arbre syntaxique, de ded5bb1 aux fichiers du dossier.** Attendu : les 3 scripts sans différence ; cellules
différentes : 02 [1, 3, 4, 9, 14], 03 [1, 2, 3, 4, 5], 04 [1, 4, 6, 9] ; « conforme : True », code retour 0.

```bash
python -X utf8 - ded5bb1 <<'EOF'
import ast, glob, json, os, subprocess, sys
BASE = sys.argv[1]
EXPECTED = {"02": [1, 3, 4, 9, 14], "03": [1, 2, 3, 4, 5], "04": [1, 4, 6, 9]}
def old(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"]).decode("utf-8")
def new(path):
    return open(path, encoding="utf-8").read()
def tree(code):
    return ast.dump(ast.parse("\n".join("" if line.startswith("%") else line for line in code.split("\n"))))
def cells(text):
    return [c for c in json.loads(text)["cells"] if c["cell_type"] == "code"]
found, scripts, ok = {}, [], True
for path in sorted(p.replace(os.sep, "/") for p in glob.glob("scripts/*.py")):
    if tree(old(path)) != tree(new(path)):
        scripts.append(path)
for path in sorted(p.replace(os.sep, "/") for p in glob.glob("notebooks/*.ipynb")):
    a, b = cells(old(path)), cells(new(path))
    ok = ok and len(a) == len(b)
    for x, y in zip(a, b):
        if tree("".join(x["source"])) != tree("".join(y["source"])):
            found.setdefault(os.path.basename(path)[:2], []).append(x["execution_count"])
ok = ok and not scripts and found == EXPECTED
print("scripts au code différent :", scripts or "aucun")
print("cellules au code différent :", found)
print("conforme :", ok)
sys.exit(0 if ok else 1)
EOF
```

Limite : prouve que le reste du code est inchangé hors commentaires. Ne dit rien des 14 cellules au code modifié,
dont l'équivalence repose sur la réexécution ; ne compare ni les sorties ni les cellules de texte.

**5. Sorties des notebooks, de ded5bb1 aux fichiers du dossier.** Attendu, avant toute réexécution : « cellules de
code examinées : 40 | sorties identiques : 38 », 2 différences admises (04 [3] et 04 [5] : l'heure écrite par
statsmodels), « différences non admises : aucune », « conforme : True », code retour 0.

```bash
python -X utf8 - ded5bb1 <<'EOF'
import difflib, glob, hashlib, json, os, re, subprocess, sys
BASE = sys.argv[1]
# Seule différence admise : l'heure écrite par statsmodels (ligne « Time: HH:MM:SS » du résumé de régression), dans les
# cellules 3 et 5 du notebook 04 (clé : deux premiers caractères du nom du notebook, valeur : numéros de cellule).
ALLOWED_TIME_CELLS = {"04": [3, 5]}
# Ligne d'heure du résumé statsmodels, et son masque : seules les heures sont remplacées, le reste de la ligne est comparé.
TIME_LINE = re.compile(r"(?m)^(Time:\s+)\d\d:\d\d:\d\d")
TIME_MASK = r"\1HH:MM:SS"
def old(path):
    return subprocess.check_output(["git", "show", f"{BASE}:{path}"]).decode("utf-8")
def new(path):
    return open(path, encoding="utf-8").read()
def cells(text):
    return [c for c in json.loads(text)["cells"] if c["cell_type"] == "code"]
def sha(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()
def signature(cell):
    """Sorties d'une cellule : texte de chaque flux (stdout, stderr) concaténé ; pour les autres sorties, text/plain
    (et tout type non image) tel quel, SHA256 des images ; les erreurs par leur nom et leur message."""
    streams, others = {}, []
    for out in cell["outputs"]:
        if out["output_type"] == "stream":
            streams[out["name"]] = streams.get(out["name"], "") + "".join(out["text"])
        elif out["output_type"] == "error":
            others.append(("error", out["ename"], out["evalue"]))
        else:
            for mime, value in sorted(out["data"].items()):
                value = "".join(value) if isinstance(value, list) else value
                others.append((out["output_type"], mime, sha(value) if mime.startswith("image/") else value))
    return streams, others
def render(sig):
    streams, others = sig
    lines = [f"{name}| {line}" for name in sorted(streams) for line in streams[name].split("\n")]
    return lines + [f"{o[0]}:{o[1]}| {line}" for o in others for line in o[2].split("\n")]
examined, identical, admitted, refused, ok = 0, 0, [], [], True
for path in sorted(p.replace(os.sep, "/") for p in glob.glob("notebooks/*.ipynb")):
    a, b = cells(old(path)), cells(new(path))
    ok = ok and len(a) == len(b)
    book, same = os.path.basename(path)[:2], 0
    for x, y in zip(a, b):
        cell, sx, sy = x["execution_count"], signature(x), signature(y)
        examined += 1
        if sx == sy:
            identical, same = identical + 1, same + 1
            continue
        if cell in ALLOWED_TIME_CELLS.get(book, []) and sx[1] == sy[1] and sx[0].keys() == sy[0].keys():
            lx, ly = sx[0].get("stdout", "").split("\n"), sy[0].get("stdout", "").split("\n")
            changed = [(p, q) for p, q in zip(lx, ly) if p != q]
            if (len(lx) == len(ly) and len(changed) == 1 and TIME_LINE.match(changed[0][0])
                    and TIME_LINE.sub(TIME_MASK, changed[0][0]) == TIME_LINE.sub(TIME_MASK, changed[0][1])
                    and sx[0].get("stderr") == sy[0].get("stderr")):
                admitted.append(f"{book} [{cell}] : Time {changed[0][0].split()[1]} -> {changed[0][1].split()[1]}")
                continue
        refused.append((book, cell, list(difflib.unified_diff(render(sx), render(sy), BASE, "dossier", n=0, lineterm=""))))
    print(f"{os.path.basename(path)} : {len(a)} contre {len(b)} cellules de code, {same} sans aucune différence")
ok = ok and not refused
print("cellules de code examinées :", examined, "| sorties identiques :", identical)
print("différences admises (une seule ligne « Time: » de statsmodels, cellules 3 et 5 du notebook 04) :", len(admitted))
for line in admitted:
    print("  ", line)
print("différences non admises :", len(refused) or "aucune")
for book, cell, lines in refused:
    print(f"  notebook {book} cellule [{cell}] :")
    for line in lines:
        print("     ", line)
print("conforme :", ok)
sys.exit(0 if ok else 1)
EOF
```

Limite : compare, cellule de code par cellule de code (repérée par son numéro d'exécution à ded5bb1), le texte des
flux (stdout et stderr, chacun concaténé), le text/plain et les autres sorties non image, l'empreinte SHA256 des
images et les erreurs. Ne compare ni l'ordre des sorties entre elles, ni les cellules de texte, ni les métadonnées,
ni les CSV et les PNG de data/ et outputs/. Ne montre pas qu'une réexécution du code donne ces sorties : c'est l'objet
du test sur clone neuf.

## DEV-023 — Lecture de la clause de non-livraison (G10) — autorisé
- Écart : le plan initial prévoit que, si une seule condition de la liste finale n'est pas remplie à la fin de
  G10, le dépôt n'est pas publié en public (ou est dépublié) et la commande est marquée « incomplète ». Trois
  conditions (push en public, topics ajoutés, post publié) ne peuvent être remplies qu'après la publication.
- Lecture retenue : toutes les cases vérifiables avant la bascule sont vérifiées avant ; la bascule, les topics
  puis le post viennent ensuite. Le post n'est publié que si toutes les autres cases sont cochées. La clause
  reste applicable : une case non remplie à la fin de G10 entraîne la dépublication et la mention « incomplète ».
- Impact : aucun sur le code, les données, les résultats ni les empreintes.
- Autorisé par : le commanditaire, le 2026-12-07.

## DEV-024 — Révision d'Eurostat du 09/12/26 : mesure, et remède par le versionnement des trois bruts de référence (G10, passe 10) — autorisé
- Écart : le plan prévoyait des bruts non versionnés, régénérés par les scripts de collecte (DEV-003 : « data/raw/*.csv
  reste ignoré »). Eurostat a révisé deux des trois jeux le 09/12/26. Un nouveau téléchargement, fait le 2026-12-10 dans un
  clone neuf, ne redonne plus les bruts du 2026-12-07 : `spr_exp_type` (SHA256 b47727d5… au lieu de ceb6a0da…) et
  `nama_10_pc` (963aa2f6… au lieu de a4c5e420…) ; `une_rt_a` est identique (876c87b4…).
- Mesure : `spr_exp_type`, 907 clés (pays, année) communes, aucune clé dans un seul des deux fichiers, 6 valeurs
  `OBS_VALUE` différentes (EA19 2024 : 29.33 -> 29.34 ; Malte 2020 à 2024 : 18.56 -> 18.62, 16.73 -> 16.91, 14.71 -> 14.85,
  13.23 -> 13.36, 13.43 -> 13.46) ; `LAST UPDATE` 26/10/26 23:00:00 -> 09/12/26 23:00:00. `nama_10_pc`, 1044 clés communes,
  3 valeurs différentes (Islande 2023 : 52145.5 -> 51968.8 ; 2024 : 52379.1 -> 52339.3 ; 2025 : 53013.7 -> 53275.8) ;
  `LAST UPDATE` 07/12/26 11:00:00 -> 09/12/26 23:00:00. Après réexécution des quatre notebooks sur ces bruts, dans `data/clean/`
  seules 5 valeurs de la colonne `social_spending_pct_gdp` changent (Malte 2020 à 2024), dans `merged_dataset.csv` et dans
  `social_spending_clean.csv` ; deux figures changent (`fig4_scatter_social_unemp.png`, `fig4_residuals.png`) ; coefficient des
  dépenses sociales 0.169626 -> 0.169406 (p 0.419432 -> 0.420130), PIB par habitant du modèle 1 -0.2630 -> -0.2630
  (p 0.043034 -> 0.043045), du modèle 2 -0.1960 -> -0.1959 (p 0.082278 -> 0.082286), R² 0.1375 -> 0.1374 et 0.2381 -> 0.2380,
  432 observations. Les valeurs de p restent du même côté de 0.05 que dans les données de référence.
- Remède : les trois bruts de référence (44 700 + 67 381 + 91 325 = 203 406 octets, chacun bien en dessous de 10 Mo, R0.11)
  sont versionnés tels que reçus, pour que tout tiers retrouve les chiffres à l'octet près en exécutant les notebooks. La ligne
  `data/raw/*.csv` est retirée de `.gitignore`. Les scripts de collecte ne changent pas : ils comparent toujours le
  téléchargement au SHA256 de référence et avertissent en cas de différence, ce qui est le moyen de repérer une
  révision. Le README décrit la marche à suivre (ne pas exécuter les scripts 02 et 03 pour retrouver les chiffres publiés).
- Remède, fins de ligne : les trois bruts reçus d'Eurostat ont des fins de ligne CRLF (619, 908 et 1045 retours chariot, mesurés en octets). Avec la règle
  `* text=auto eol=lf` seule, Git les convertirait en LF à l'ajout : mesure de la passe 11, les fichiers stockés par Git feraient 44 081, 66 473 et 90 280 octets
  au lieu de 44 700, 67 381 et 91 325, avec des SHA256 différents de ceux de référence. La règle `data/raw/*.csv -text` est donc ajoutée à `.gitattributes` :
  aucune conversion, blobs de 44 700, 67 381 et 91 325 octets, SHA256 égaux à la référence (mesuré dans une copie hors dépôt).
- Royaume-Uni : `social_spending_raw.csv` contient 19 lignes `UK` (années 2000 à 2018), pays tiers depuis 2020. Ces lignes sont
  versionnées avec le brut, qui n'est pas modifié (sinon le SHA256 de référence ne permettrait plus de détecter une
  révision). Aucune ne sert à un calcul : les quatre fichiers de `data/clean/` ne contiennent que les 27 codes de l'UE.
  Le README le signale dans une section « Licence et réutilisation des données ».
- Texte du notebook 04 : sa cellule Markdown cite les valeurs du 7 décembre ; elle n'est pas régénérée (les notebooks ne sont
  pas modifiés).
- Impact : fichiers suivis modifiés ou ajoutés : `.gitignore`, `.gitattributes`, `README.md`, `deviations.md`, `registry/artifacts.md`,
  `requirements-freeze.txt` (nouveau), trois CSV dans `data/raw/` (nouveaux). Les empreintes citées dans les fiches du
  registre pour `.gitignore` et `.gitattributes` (ARTIFACT-000) et `README.md` (ARTIFACT-009) doivent être mises à jour. Aucun changement du code
  des scripts et des notebooks, des données propres et des résultats de référence.
- Autorisé par : le commanditaire, le 2026-12-10 (passe 11, décision D1)

## DEV-025 — Limite de la commande 5 : lignes « Date: » et « Time: » de statsmodels ; comparateur du clone neuf (G10, passe 10) — autorisé
- Écart : la commande 5 de DEV-022 n'admet, comme différence de sortie avant toute réexécution, que la ligne « Time: » du
  résumé de régression de statsmodels (cellules 3 et 5 du notebook 04). Une exécution faite un autre jour que le
  2026-12-07 change aussi la ligne « Date: » de chacun de ces deux résumés : le fichier `outputs/regression_summary.txt` montre
  alors 4 lignes différentes, 2 « Date: » et 2 « Time: ». D'après son code (condition `len(changed) == 1`), la commande 5, appliquée
  telle quelle à des notebooks exécutés un autre jour, refuserait ces deux cellules (lecture du code, non exécutée dans ce cas).
- Remède : un comparateur, `comparer_clone_neuf.py`, est le code de la commande 5 extrait par programme de ce fichier, avec un seul
  changement : dans les cellules 3 et 5 du notebook 04, les seules différences admises sont exactement une ligne « Date: » et une
  ligne « Time: », chacune identique à l'ancienne une fois la date (ou l'heure) masquée ; tout le reste est strictement
  identique. Le commit de base est passé en argument. Sur le clone neuf du 2026-12-10, avec les bruts de référence : 40 cellules de
  code examinées, 38 sorties identiques, 2 différences admises, aucune refusée, conforme True. Quatre témoins hors dépôt
  doivent échouer et ont échoué (conforme False, code retour 1) : W1, un chiffre de la ligne R-squared de la cellule 3 du
  notebook 04 changé ; W2, un chiffre d'un coefficient de la cellule 5 changé ; W3, un chiffre d'une sortie du notebook 02
  changé ; W4, la ligne « Date: » de la cellule 3 changée sans la ligne « Time: », ce qui montre que les deux lignes sont exigées.
- Disponibilité : le comparateur est versionné sous `tests/comparer_clone_neuf.py` ; les quatre témoins W1 à W4 sont décrits ci-dessus mais leur script n'est pas versionné.
  Lancement, depuis la racine du dépôt, après exécution des notebooks, avec le commit de base en argument : `python tests/comparer_clone_neuf.py COMMIT_DE_BASE`
  (par exemple `python tests/comparer_clone_neuf.py HEAD`) ; code retour 0 si conforme, 1 sinon.
- Limite héritée de la commande 5 : elle compare les sorties des cellules de code, pas les cellules de texte, ni l'ordre des
  sorties, ni les CSV et PNG.
- Impact : aucun sur le code, les données, les résultats ni les empreintes.
- Autorisé par : le commanditaire, le 2026-12-10 (passe 11, décision D1)

## DEV-026 — Fins de ligne des notebooks exécutés sous Windows, et paquets non épinglés qui diffèrent d'une installation à l'autre (G10, passe 10) — constaté par l'agent
- Fins de ligne : après exécution sous Windows, les quatre notebooks du clone neuf contiennent des retours chariot (CRLF), comptés en
  octets : 608, 1580, 817 et 714 ; les quatre notebooks de HEAD n'en contiennent aucun, ni `outputs/regression_summary.txt`.
  DEV-002 le prévoyait pour `nbconvert` (« normalisés en LF après chaque exécution ») ; `.gitattributes` fixe `text=auto eol=lf`.
  Sans effet sur le contenu des cellules.
- Paquets non épinglés : le clone neuf (installation de `requirements.txt` le 2026-12-10) et l'environnement de développement
  ont tous deux 113 paquets ; huit diffèrent de version, tous des dépendances indirectes absentes de `requirements.txt` :
  async-lru 2.5.0 contre 2.4.0, jedi 0.20.2 contre 0.20.1, jupyter_server 2.21.2 contre 2.21.1, jupyterlab_server 2.29.0 contre
  2.28.1, parso 0.8.8 contre 0.8.7, pip 25.0.1 contre 26.3, platformdirs 4.14.10 contre 4.14.9, terminado 0.19.0 contre
  0.18.1. Les sorties de référence (CSV et PNG) sont identiques malgré ces différences. `requirements-freeze.txt` consigne
  l'environnement testé.
- Impact : aucun sur le code, les données, les résultats ni les empreintes.
- Constat de l'agent, aucune décision requise.
