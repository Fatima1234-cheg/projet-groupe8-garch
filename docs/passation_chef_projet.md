# Passation : Chef de projet / Finance (Touria -> Chayma)

## Ce qui est fait (S1-S4)
- Schéma de la base de données (S1), Gantt prévisionnel (`docs/gantt_previsionnel.*`).
- S2 : `docs/formules_garch.md`, README, notebook 02 (estimation, résidus, prévisions), rapport S2, tag v0.2.
- S3 : vues Odoo `masi_vol` (formulaire, liste, recherche, graphique, jauge), `docs/correspondance_champs.md`,
  Gantt réalisé, rapport S3, tag v0.3.
- S4 : métriques (`src/metriques.py`), étude de chocs (`src/chocs.py`), notebook 05 (GARCH vs LSTM vs persistance),
  rotation, Gantt prévu vs réalisé, tag v0.4.

## Ce qui reste (S5-S7)
- Rapport final rédigé à 80 % en S6, avec le Gantt prévu et réalisé, puis remise en S7.
- Diapositives des mini-comptes rendus et de la soutenance (15 min, avec démonstration).
- Tenir à jour `docs/gantt_source.xlsx` et exporter `docs/gantt_realise.png`.
- Vérifier au moins 1 commit par semaine et par personne (`git shortlog -sn --since="7 days ago"`).

## Comment relancer
- Rapports LaTeX : compiler `rapport_Sx_groupe8.tex` avec pdflatex (paquet `babel` français requis, logo dans `figures/logo_ensa.png`).
- Tag de fin de semaine : `git tag -a vX.Y -m "Prénom: fin semaine N"` puis `git push --tags`.
- Journal Git : `git log --format="%h | %an | %s" | Out-File -Encoding utf8 figures/git_log_sN.txt`.

## Pièges rencontrés
- PowerShell écrit en UTF-16 avec `>` : utiliser `Out-File -Encoding utf8`.
- Dans les commandes Odoo, remplacer `NOM_BASE` par le vrai nom de base (`projet_masi`).
- Après un formatage du PC, la base Odoo est perdue : refaire `docker compose up -d --build` puis `-i cours_derives`.
- Ne jamais écraser `__manifest__.py` ni `ir.model.access.csv` du TP 0 : les compléter.
- Noter uniquement des résultats réels dans les rapports.