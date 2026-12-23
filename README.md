# Projet 8 — Prévision de la volatilité du MASI (GARCH(1,1) et LSTM)

**Module :** Finance des Marchés et ERP — **Établissement :** ENSA Safi (Université Cadi Ayyad Marrakech)  
**Formation :** Cycle Ingénieur Informatique Décisionnelle et IA — **Encadrant :** Pr. Abdelilah JRAIFI — **Année :** 2026–2027

Ce projet prévoit la volatilité conditionnelle de l’indice **MASI** de la Bourse de Casablanca à 1, 5 et 10 jours à l’aide d’un modèle **GARCH(1,1)** à innovations Student-*t*, puis la compare à un réseau neuronal **LSTM** et à une référence naïve (persistance). Les deux modèles sont intégrés dans **Odoo 17** via l’extension du module `cours_derives` (version `17.0.1.2.0`), avec affichage d’une jauge de régime, de graphiques et d’un onglet de comparaison. Le **MADEX** est hors périmètre faute de série historique CSV disponible dans le dépôt.

---

## Prérequis

- **Docker** et **Docker Compose** (pour Odoo 17 et PostgreSQL 15).
- **Python** (les tests hors Docker ont été exécutés avec Python 3.11.5 ; d’après `docs/passation_quant_s6.md`, éviter Python 3.15 pour TensorFlow).
- Dépendances Python figées dans [requirements.txt](requirements.txt) : `arch==9.0.0`, `pandas==2.3.3`, `numpy==2.2.6`, `scipy==1.15.3`, `statsmodels==0.15.0`, `matplotlib==3.10.9`, `openpyxl==3.1.5`, `pytest==9.2.0`, `jupyter==1.1.1`, `tensorflow-cpu==2.21.0`, `keras==3.12.4`.

---

## Installation et lancement

```bash
docker compose up -d --build
```

Ouvrir ensuite [http://localhost:8069](http://localhost:8069).

- **Services Docker** ([docker-compose.yml](docker-compose.yml)) : `db` (`postgres:15`, utilisateur/mot de passe `odoo`) et `web` (`odoo:17.0` construit via [Dockerfile](Dockerfile) avec les bibliothèques ci-dessus et `PYTHONPATH=/opt`).
- **Volumes montés dans `web`** : `./odoo_addons` → `/mnt/extra-addons`, `./src` → `/opt/quant`, `./data` → `/mnt/data`, `./modeles` → `/mnt/modeles`.
- **Installation / mise à niveau du module dans Odoo** : menu **Apps** → retirer le filtre « Applications » → rechercher **`cours_derives`** (*Cours - Produits derives*) → **Activer** (ou **Mettre à niveau**). En ligne de commande :
  ```bash
  docker compose exec web odoo -d projet_masi --db_host db --db_user odoo --db_password odoo -u cours_derives --stop-after-init
  docker compose restart web
  ```

---

## Utilisation dans Odoo 17

Menu principal : **Derives**
- **Forwards** (`cours.forward`) — socle TP 0.
- **Options** (`cours.option`) — socle TP 0.
- **Volatilité MASI (GARCH)** (`cours.masi_vol`, action *Volatilité MASI/MADEX*).

Un enregistrement de démonstration (`data/demo_masi_vol.xml`) est préconfiguré sur `MASI`, `/mnt/data/raw/masi_historique.csv`, fenêtre `1000` séances et distribution `Student-t` (aucun résultat n’est pré-rempli).

Dans le formulaire d’une fiche **Volatilité MASI (GARCH)**, les boutons disponibles dans l’en-tête sont :
- **Récupérer les données et estimer** (`action_recuperer_donnees`) : estime le GARCH(1,1), calcule les prévisions à 1, 5 et 10 jours, les seuils de régime (percentiles 25 % et 75 %) et la jauge HTML.
- **Voir le graphique** (`action_voir_graphique`, visible après estimation) : ouvre la courbe de volatilité conditionnelle historique et la prévision sur 10 jours (`cours.masi_vol.ligne`).
- **Prévoir avec le LSTM** (`action_estimer_lstm`) : charge `modeles/lstm_masi.keras` (en cache mémoire après le premier appel) et prévoit la volatilité du lendemain.
- **Estimer GARCH + LSTM** (`action_estimer_tout`) : enchaîne les deux boutons précédents (bouton de démonstration).
- **Charger la comparaison (test)** (`action_charger_comparaison`) : lit `data/processed/comparaison_modeles.csv` et renseigne l’onglet **Comparaison GARCH / LSTM (test)**.

Onglets du formulaire : **Série historique et prévision** et **Comparaison GARCH / LSTM (test)**.  
Filtres de recherche : **MASI**, **Régime élevé** (groupement par **Régime** ou **Indice**).

> *Remarque :* le premier clic sur le LSTM charge TensorFlow et le modèle (33 231,1 ms mesurés dans `e1_bouton_lstm.png`, 25 975,5 ms dans `f2_demo_estimee.png`). Par ailleurs, `vol_1j` (volatilité conditionnelle GARCH) et `vol_lstm_1j` (écart-type glissant sur 5 jours prévu par le LSTM) n’ont pas exactement la même définition.

---

## Tests

### Tests Python (`pytest`)

```bash
python -m pip install -r requirements.txt
pytest -v
```

Sur la branche `docs/rapport-s6`, la suite complète compte **58 tests réussis sur 58** (incluant `tests/test_depot.py` : 6/6 et `tests/test_inference_sans_tf.py` : 5/5).

### Tests Odoo (`TestMasiVol`)

```bash
docker compose exec web odoo -d projet_masi --db_host db --db_user odoo --db_password odoo -u cours_derives --test-enable --test-tags /cours_derives --stop-after-init --no-http
```

Résultat vérifié (capture `figures/e9_tests_odoo.png`) : `0 failed, 0 error(s) of 9 tests when loading database 'projet_masi'`.

### Vérification sur base vierge

Le script [scripts/verifier_installation.sh](scripts/verifier_installation.sh) teste l’installation sur une base neuve `verif_vierge` et génère `installation_vierge.log` (ignoré par `.gitignore`).  
**Attention :** il exécute `docker compose down -v`, ce qui supprime tous les volumes Docker locaux (bases existantes).

---

## Données

- **Source brute** : `data/raw/masi_historique.csv` (Investing.com).
- **Couverture** : 2 480 cours journaliers du **11/11/2016 au 11/11/2026**, soit **2 479 rendements logarithmiques** (du **14/11/2016 au 11/11/2026**).
- **Découpage chronologique 80/20** : `data/processed/train.csv` (1 983 observations, 14/11/2016 → 01/11/2024) et `data/processed/test.csv` (496 observations, 04/11/2024 → 11/11/2026).
- **Fichiers générés** : `rendements.csv`, `previsions_lstm_test.csv`, `comparaison_modeles.csv`, `robustesse_lstm.csv`.
- **MADEX** : hors périmètre (aucun CSV MADEX disponible dans le dépôt).

---

## Reproduction

La procédure détaillée est prévue dans [docs/reproduire.md](docs/reproduire.md) *(actuellement vide dans le dépôt — à compléter)*. D’après [docs/passation_quant_s6.md](docs/passation_quant_s6.md) :

1. Exécuter les notebooks dans l’ordre `01` à `07` (`Restart & Run All`) :
   - `01_donnees_masi.ipynb` → nettoyage, tests statistiques et export `train.csv` / `test.csv`.
   - `02_modele_python.ipynb` → estimation GARCH(1,1)-$t$, diagnostics et bonus GJR-GARCH.
   - `03_service_garch.ipynb` → validation du service appelé par Odoo.
   - `04_lstm_entrainement.ipynb` → entraînement et sauvegarde de `modeles/lstm_masi.keras` *(attention : écrase le modèle existant)*.
   - `05_comparaison_garch_lstm.ipynb` → métriques (`comparaison_modeles.csv`) et étude de chocs.
   - `06_complements.ipynb` → distribution des rendements, erreurs absolues et régimes.
   - `07_robustesse_lstm.ipynb` → robustesse du LSTM sur 5 graines (`robustesse_lstm.csv`).
2. Lancer `pytest -v`.

---

## Structure du projet

```text
projet-groupe8-garch/
├── Dockerfile
├── docker-compose.yml
├── pytest.ini
├── requirements.txt
├── README.md
├── data/
│   ├── raw/masi_historique.csv
│   └── processed/
├── docs/
│   ├── rapport/
│   │   ├── plan.md
│   │   ├── rapport_final.tex
│   │   ├── reste_a_faire.md
│   │   └── sections_fatima.md
│   ├── gantt.py
│   ├── gantt_source.xlsx
│   ├── gantt_previsionnel.png
│   ├── gantt_realise.png
│   ├── gantt_realise_s5.png
│   ├── correspondance_champs.md
│   ├── fiche_lecture.pdf / .tex
│   ├── formules_garch.md
│   ├── passation_*.md
│   ├── reproduire.md
│   ├── resultats_reels.md
│   ├── rotation_roles.md
│   └── schema_bdd*.png / .py
├── figures/
├── modeles/
│   ├── lstm_masi.keras
│   └── lstm_masi_meta.json
├── notebooks/
│   └── 01..07_*.ipynb
├── odoo_addons/cours_derives/
│   ├── __init__.py
│   ├── __manifest__.py
│   ├── data/
│   ├── models/
│   ├── security/
│   ├── tests/
│   └── views/
├── scripts/
│   └── verifier_installation.sh
├── src/
└── tests/
```

---

## Équipe et rôles (Groupe 8)

Une rotation des rôles a été effectuée à la fin de la semaine 4 ([docs/rotation_roles.md](docs/rotation_roles.md)) :

| Membre | Rôle S1–S4 | Rôle S5–S7 | Relit la PR de |
|---|---|---|---|
| **CHIGUER Touria** | Cheffe de projet / Finance | Quant / Data | Siham |
| **BOUZARMIN Siham** | Quant / Data | Développeuse Odoo | Fatima |
| **CHEGDANI Fatima** | Développeuse Odoo | Ingénieure IA / Testeuse | Chayma |
| **EL HOUMA Chayma** | Ingénieure IA / Testeuse | Cheffe de projet / Finance | Touria |
