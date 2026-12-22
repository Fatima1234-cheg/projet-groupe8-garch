# Passation Développeur Odoo — S4 (Fatima)

## Structure du module
- `odoo_addons/cours_derives/` : module principal
  - `models/masi_vol.py` : modèle `cours.masi_vol` (GARCH + champs LSTM préparés)
  - `views/masi_vol_views.xml` : formulaire, liste, recherche, graphique
  - `tests/test_masi_vol.py` : tests des champs calculés, de la jauge et de l'écart LSTM
- `Dockerfile` : `odoo:17.0` + `tensorflow-cpu==2.21.0` (aligné sur `tf_version` de Chayma)

## Comment mettre à niveau le module
1. `docker compose restart web`
2. Odoo → Applications → « cours_derives » → **Mettre à niveau**

## Pièges rencontrés
- **`python` vs `python3`** : dans l'image Odoo, l'exécutable est `python3`.
- **Indentation Python** : le fichier `masi_vol.py` avait un bloc `_compute_jauge_html` mal indenté → corrigé.
- **Jauge** : la jauge est un `fields.Html` custom (pas un widget natif) — `sanitize=False` est nécessaire pour que le HTML s'affiche.

## Pour la S5 (reprise par Siham)
- Le champ `vol_lstm_1j` est prêt mais **rempli par import** en S4 (pas d'inférence Odoo).
- En S5, appeler `src/lstm_inference.py` (Chayma) depuis un bouton Odoo, en montant `models/` en volume read-only.
- Métadonnées à lire : `models/lstm_masi_meta.json` (`longueur=30`, `echelle=0.7405`, `eps=1e-4`, `tf_version=2.21.0`).