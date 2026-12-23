# Passation Quant / Data : fin de la S6

Auteure : Touria, branche `feature/figures-repro`.

## Ce qui est fait
- Notebooks 01, 02, 03, 05 et 06 exécutés de bout en bout (Restart & Run All).
- Notebooks 04 et 07 (TensorFlow) : non ré-exécutés par Touria, à confirmer par Fatima.
- Figure f4 (zoom sur l'épisode de plus forte volatilité) produite.
- Figures e5, e6, e7 uniformisées (titres et axes en français).
- `docs/reproduire.md`, `docs/formules_garch.md` et la fiche de lecture finalisés.
- MADEX : hors périmètre. Seul `data/raw/masi_historique.csv` (Investing.com) est disponible, le projet porte sur le MASI.

## Valeurs réelles
- Données : 2480 cours du MASI, du 11/11/2016 au 11/11/2026 (2479 rendements).
- Modèle LSTM : `modeles/lstm_masi.keras`, environ 89 Ko.
- Kurtosis des rendements : 23.37.
- Part du test en régime faible : 0.046 ; en régime élevé : 0.655.

## Reste à faire (S7)
- Rapport final et soutenance.
- Notebook 07 (robustesse LSTM de Fatima) à exécuter après son merge.

## Comment relancer
Suivre `docs/reproduire.md` : notebooks dans l'ordre 01 à 07, puis `pytest -v`.

## Pièges
- Le notebook 04 ré-entraîne le LSTM : il écrase `modeles/lstm_masi.keras`.
- TensorFlow exige un Python compatible. Avec Python 3.15, l'installation échoue : utiliser 3.12 ou 3.13.
- Ne pas committer `modeles/` ni `data/processed/` s'ils sont modifiés par accident.