# Passation : Quant / Data (Touria)

## Ce qui est fait (S5)
- `src/comparaison_io.py` : lecture de `comparaison_modeles.csv` et choix du meilleur modèle
  (4 tests dans `tests/test_comparaison_io.py`).
- Suite pytest : 43 tests réussis, 1 ignoré (sortie de `pytest -v`).
- Notebook 06 (`notebooks/06_complements.ipynb`) :
  - Distribution des rendements du train : kurtosis = 23,37, très au-dessus de 3 (loi normale).
    Le QQ-plot montre des queues épaisses, ce qui justifie la loi de Student dans le GARCH.
  - Zones de régime : seuils P25 et P75 de la volatilité conditionnelle du train.
    Part du test en régime faible = 4,6 %, en régime élevé = 65,5 %.
  - Erreurs absolues des trois modèles (boîtes à moustaches, `figures/e6_erreurs_modeles.png`).
- Figures : `e5_distribution.png`, `e6_erreurs_modeles.png`, `e7_regimes.png`.
- MADEX : [A COMPLETER : traité (valeurs) ou hors périmètre (un seul indice, le MASI)].

## Ce qui reste
- Graphiques complémentaires pour le rapport final (S6).
- Mettre à jour `docs/resultats_reels.md` avec les valeurs des notebooks 05 et 06.
- Préciser pourquoi 1 test est ignoré (`pytest -rs`).

## Comment relancer
- Notebook 06 : « Restart & Run All » (`comparaison_modeles.csv` et `previsions_lstm_test.csv`
  doivent exister dans `data/processed/`).
- Tests : `pytest -v`.

## Pièges
- Le notebook 06 dépend du notebook 05 (fichiers `comparaison_modeles.csv` et `previsions_lstm_test.csv`).
- Les seuils de régime viennent du train (P25 et P75) : le test est plus volatil que le train,
  d'où 65,5 % de jours en régime élevé. Ce n'est pas une erreur du code.
- Ne pas inventer de données MADEX : sans CSV réel, le MADEX est hors périmètre.