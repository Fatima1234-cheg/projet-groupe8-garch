# Passation Ingénieur IA / Testeur (S4 → S5)

**Auteure :** Chayma EL HOUMA  
**Branche :** `feature/lstm-modele`  
**Version TensorFlow / Keras utilisée :** `TensorFlow 2.21.0` (`Keras 3.14.0`)

---

## 1. Ce qui a été réalisé

- **Construction et entraînement (`src/lstm_model.py`)** :
  - `construire_lstm()` : réseau séquentiel `Input(30, 2) -> LSTM(32) -> Dropout(0.1) -> Dense(16, relu) -> Dense(1)`, optimiseur Adam (`lr=1e-3`), perte MSE, graine fixée (`seed=42`).
  - `entrainer()` : entraînement avec `EarlyStopping` sur `val_loss` (`patience=10`, `restore_best_weights=True`).
- **Inférence (`src/lstm_inference.py`)** :
  - `_charger()` : chargement unique en cache (`@lru_cache(maxsize=2)`) du modèle `.keras` et de ses métadonnées JSON.
  - `prevoir_vol_lendemain()` : vérifie la longueur (`>= 30` rendements) et la finitude des rendements récents, normalise par `echelle`, construit `(ret, |ret|)` et renvoie `max(exp(y_log) - eps, eps)`.
- **Notebook d'entraînement (`notebooks/04_lstm_entrainement.ipynb`)** :
  - Préparation sur `data/processed/rendements.csv` avec `longueur=30` et proxy `rolling(5).std()` : **2449 fenêtres** réparties chronologiquement en **1661 train**, **292 validation** (`part_val=0.15`) et **496 test**.
  - Normalisation calculée uniquement sur le train (`echelle = 0.7405`), cible transformée `log(y + 1e-4)`.
  - Arrêt anticipé atteint à **60 époques** (meilleure `val_loss = 0.1195`). Courbe enregistrée dans `figures/d3_courbe_apprentissage.png`.
  - Évaluation sur les 496 jours de test :
    - **LSTM :** `RMSE = 0.2527` | `MAE = 0.1614` (écart-type des prédictions = `0.5416` vs proxy = `0.6118`, modèle non constant).
    - **Persistance (référence) :** `RMSE = 0.2873` | `MAE = 0.1818`.
- **Artefacts sauvegardés et tests** :
  - `modeles/lstm_masi.keras` (`91 551` octets) et `modeles/lstm_masi_meta.json`.
  - `data/processed/previsions_lstm_test.csv` (496 lignes pour la comparaison GARCH vs LSTM).
  - `tests/test_lstm_model.py` : vérifie la forme de sortie `(4, 1)`, la sauvegarde/rechargement `.keras` (`atol=1e-6`) et `prevoir_vol_lendemain`.

---

## 2. Comment réentraîner le modèle

1. Utiliser **Python 3.11** avec **TensorFlow `2.21.0`** (`pip install tensorflow-cpu==2.21.0` ou `tensorflow==2.21.0`).
2. Vérifier que `data/processed/rendements.csv` et `data/processed/train.csv` sont à jour.
3. Ouvrir `notebooks/04_lstm_entrainement.ipynb` dans Jupyter et lancer **Kernel → Restart & Run All**.
4. Vérifier la mise à jour de `figures/d3_courbe_apprentissage.png`, `modeles/lstm_masi.keras`, `modeles/lstm_masi_meta.json` et `data/processed/previsions_lstm_test.csv`, puis exécuter `pytest -v`.

---

## 3. Pièges à éviter et points de vigilance

- **Version TensorFlow dans Docker (critique pour Fatima) :** installer exactement **`tensorflow-cpu==2.21.0`** (ou `tensorflow==2.21.0`) dans le `Dockerfile` Odoo. Une version différente peut empêcher le rechargement de `modeles/lstm_masi.keras`.
- **Risque de LSTM constant :** toujours contrôler `pred.std()` par rapport à `y[m_te].std()`. Si `pred.std()` tend vers `0`, revoir la transformation de la cible (`log(y + eps)`), l'échelle ou le nombre d'époques/patience avant d'interpréter les métriques.
- **Aucune fuite du jeu de test :** ne jamais utiliser le jeu de test pour `EarlyStopping` (toujours la validation chronologique issue du train) ni pour calculer `echelle`.
- **Métriques provisoires dans le notebook 04 :** `src/metriques.py` (PR de Touria) n'étant pas encore mergé lors de l'entraînement, la cellule 2 utilise un bloc `try/except ImportError` définissant `rmse` et `mae` en secours.
- **Capture finale (`figures/d6_pytest.png`) :** à réaliser après le merge de toutes les PR de la S4 (dont `src/metriques.py` et Docker).
