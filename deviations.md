# Écarts par rapport au document de commande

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

## DEV-003 — data/clean/*.csv versionné (G0) — exigé par R0.11 et la mission
Condition : chaque fichier < 10 Mo (à vérifier avant chaque git add). data/raw/*.csv reste ignoré.

## DEV-004 — Quatre notebooks (la mission en annonce 3)
Les gates G2, G3, G6, G7, G9 et la checklist finale en exigent 4 ; R0.7 interdit de réduire le périmètre.

## DEV-005 — `%matplotlib inline` requis (à appliquer en G6 et G7) — autorisé (validation G0)
Avec matplotlib 3.8.0, matplotlib-inline 0.2.2 et ipython 9.19.1, `plt.show()` ne produisait que
du texte. Avec la ligne magique, la sortie contient bien image/png (testé en G0).
