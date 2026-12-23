# Resultats reels (S5)

| Valeur | Resultat | Source | Qui remplit |
|---|---|---|---|
| vol_1j (GARCH) | 1,3522 % | passation_dev_odoo_s5.md | Siham |
| vol_lstm_1j | 1,1893 % | passation_dev_odoo_s5.md | Siham |
| Ecart (LSTM - GARCH) | -0,1629 | passation_dev_odoo_s5.md | Siham |
| Temps 1er appel LSTM | 33 231,1 ms | passation_dev_odoo_s5.md | Siham |
| Temps 2e appel LSTM | a completer | champ temps_lstm_ms | Siham |
| Test d'equivalence | 1 réussi | passation_ingenieur_ia_s5.md | Fatima |
| GARCH : RMSE / MAE / QLIKE | 0,3173 / 0,2323 / 0,2568 | comparaison_modeles.csv | Touria |
| LSTM : RMSE / MAE / QLIKE | 0,2527 / 0,1614 / 0,3160 | comparaison_modeles.csv | Touria |
| Persistance : RMSE / MAE / QLIKE | 0,2873 / 0,1818 / 0,3652 | comparaison_modeles.csv | Touria |
| Jours de test | 496 | notebook 06, cellule 1 | Touria |
| Kurtosis (train) | 23,37 | notebook 06, cellule 2 | Touria |
| Part en regime faible / eleve | 4,6 % / 65,5 % | notebook 06, cellule 4 | Touria |
| TensorFlow | 2.21.0 (requirements, Dockerfile, meta) | fichiers du depot | Fatima |
| Keras (Docker) | 3.12.4 | passation_dev_odoo_s5.md | Fatima |
| Tests reussis (pytest, Odoo) | test_depot : 6 passed ; suite Odoo : a completer | pytest test_depot.py | Fatima |
| Commits (total, toutes branches) | Touria 43, Siham 36, Chayma 24, Fatima 24 (a relancer apres les fusions) | git shortlog -sn --all | Chayma |

MADEX : non traite. La cellule "MADEX" du notebook 06 lit masi_historique.csv.