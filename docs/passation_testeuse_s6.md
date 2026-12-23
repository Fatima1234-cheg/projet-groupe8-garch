# Passation de la testeuse — Semaine 6

## Responsable

Fatima — branche `test/evaluation-finale`

## Travaux realises

- Ajout du notebook d'etude de robustesse du LSTM sur cinq graines.
- Ajout des tests de coherence du depot dans `tests/test_depot.py`.
- Figeage des versions principales dans `requirements.txt` et alignement du `Dockerfile`.
- Ajout du script `scripts/verifier_installation.sh` pour une installation sur base vierge.

## Reproduction

1. Executer les notebooks dans l'ordre documente.
2. Executer `pytest -v`.
3. Sur Git Bash ou WSL, executer `bash scripts/verifier_installation.sh`.
4. Ouvrir `verif_vierge` dans Odoo et verifier le menu, la demonstration et les boutons.

## Points a conserver

- Ne pas inventer de chiffres : renseigner le rapport a partir du notebook 07 et du journal d'installation.
- L'etude de robustesse compare les cinq graines au resultat GARCH et a la persistance.
- La commande d'installation vierge supprime toutes les bases Docker locales.

## Resultats obtenus

- Moyenne RMSE des cinq graines : `0.248521`
- Moyenne MAE des cinq graines : `0.163603`
- Moyenne QLIKE des cinq graines : `0.255924`
- Ecarts-types : RMSE `0.006505`, MAE `0.005919`, QLIKE `0.016658`
- Le LSTM bat GARCH sur RMSE et MAE pour les 5 graines, sur QLIKE pour 3 graines sur 5.
- Le LSTM bat la persistance sur RMSE, MAE et QLIKE pour les 5 graines.
