# Reste à faire pour finaliser le rapport (S6 → S7)

| Élément manquant / à finaliser | Section / Fichier | Responsable | État / Source attendue |
|---|---|---|---|
| Modèle LaTeX `rapport_S4.tex` et `figures/logo_ensa.png` | `docs/rapport/rapport_final.tex` | Chayma | Absent du dépôt ; structure reconstruite à partir de `docs/fiche_lecture.tex` et `docs/rapport/plan.md`. Logo à ajouter si souhaité. |
| Compilation LaTeX (`pdflatex` en 2 passes) | `docs/rapport/rapport_final.tex` | Chayma | `pdflatex` non installé sur le poste courant ; à compiler (Overleaf ou TeX Live/MiKTeX) pour vérifier les références croisées et l'absence d'erreur. |
| Vérification base vierge (`installation_vierge.log`, captures `f5` et `f6`) | Section 4 / `figures/` | Chayma / Siham | `scripts/verifier_installation.sh` présent, mais `installation_vierge.log`, `f5` et `f6` absents du dépôt. |
| Rédaction finale Section 2 (Théorie GARCH) | Section 2 | Siham | Plan et formules repris depuis `docs/formules_garch.md` ; rédaction narrative et relecture à finaliser par Siham. |
| Relecture Section 3 (Données MASI) | Section 3 | Touria | Chiffres et figures intégrés depuis le notebook 01 ; relecture par Touria. |
| Rédaction finale Section 5 (Intégration Odoo) + temps 2e appel LSTM | Section 5 / Table Odoo | Siham | Valeurs des captures `e1`, `e2`, `f2` intégrées ; temps du 2e appel LSTM (`temps_lstm_ms` en cache) à relever dans Odoo. |
| Relecture croisée Section 7 (Résultats et chocs) | Section 7 | Touria & Fatima | Chiffres et figures intégrés depuis `comparaison_modeles.csv` et notebooks 05–07 ; relecture finale à effectuer. |
| Mise à jour Gantt S6 (`gantt_source.xlsx` et `gantt_realise.png`) | Section 8 / `docs/` | Chayma | Réalisé à l'étape 2 ; intégrer `docs/gantt_realise.png` à la place de `gantt_realise_s5.png` dans le rapport. |
| Captures `f7_gantt_realise.png` et `f8_git.png`, journal `figures/git_log_s6.txt` | Section 8 / `figures/` | Chayma | À produire à l'étape 6 après fusion de la PR `docs/rapport-s6` et tag `v0.6`. |
| Fiche de passation S6 de Siham | `docs/passation_dev_odoo_s6.md` | Siham | Absente du dépôt (seule `passation_dev_odoo_s5.md` est présente). |
| Fiche de passation S6 de Chayma | `docs/passation_chef_projet_s6.md` | Chayma | À rédiger à l'étape 5. |
