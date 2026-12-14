# Passation Ingénieure IA / Testeuse — S5 vers S6

**Auteure :** Fatima CHEGDANI  
**Branche de travail :** `test/integration-lstm`  
**État :** fusionnée dans `main`  
**Commit présent dans `main` :** `90489e3` — tests d'intégration LSTM et tests Odoo  
**Environnement Odoo :** Odoo 17, PostgreSQL 15, Docker  

---

## 1. Réalisations de la S5

### 1.1 Inférence LSTM découplée de TensorFlow

`src/lstm_inference.py` sépare maintenant la préparation des données du chargement du modèle :

- `_charger_meta(chemin_meta)` lit et met en cache les métadonnées JSON (`longueur`, `echelle`, `eps`).
- `_charger_modele(chemin_modele)` importe Keras et charge le modèle `.keras` à la demande.
- `preparer_entree(rendements, longueur, echelle)` ne dépend pas de TensorFlow. Elle vérifie que l'historique est assez long, normalise les derniers rendements et prépare les canaux `ret` et `abs_ret`, de forme `(1, longueur, 2)`.
- `prevoir_vol_lendemain(...)` prépare l'entrée, prédit la cible logarithmique et renvoie `max(exp(y_log) - eps, eps)`.

Cette organisation permet de tester la préparation et les validations sans installer TensorFlow. Si le nombre de rendements est insuffisant, une `ValueError` est levée avant le chargement du modèle.

### 1.2 Tests Python

`tests/test_inference_sans_tf.py` contient cinq tests indépendants de TensorFlow :

| Test | Vérification |
|---|---|
| `test_preparer_entree_forme_et_echelle` | Forme, normalisation et canal absolu |
| `test_preparer_entree_valeur_absolue` | Valeur absolue des rendements négatifs |
| `test_pas_assez_de_rendements` | Erreur si l'historique est trop court |
| `test_prevoir_vol_lendemain_postraitement` | Transformation `exp(y_log) - eps` |
| `test_vol_toujours_positive` | La volatilité prédite reste supérieure ou égale à `eps` |

`tests/test_lstm_equivalence.py` compare l'inférence utilisée par Odoo aux prévisions sauvegardées du notebook 04, à trois dates représentatives avec une tolérance relative de `1e-3`.

`tests/test_lstm_model.py` vérifie la forme de sortie, la sauvegarde/recharge du modèle et l'inférence avec un petit modèle de test.

**Résultats exécutés pendant la passation :**

- Tests sans TensorFlow : **5 réussis**.
- Test d'équivalence : **1 réussi** avec l'environnement virtuel `venv_tf`.
- Tests du modèle : **3 réussis** avec `venv_tf`.

### 1.3 Tests Odoo

Les tests de `odoo_addons/cours_derives/tests/test_masi_vol.py` couvrent les calculs existants et les actions LSTM/comparaison. Les dépendances externes sont remplacées par des mocks dans les tests des boutons.

Le test `test_bouton_lstm_stocke_la_prevision` vérifie notamment le stockage de `vol_lstm_1j`, le calcul de `ecart_garch_lstm`, la date et la durée d'inférence.

**Résultat Odoo après restauration du code valide :** `0 failed, 0 error(s) of 9 tests`.

### 1.4 Test de régression volontaire

Pour vérifier que la suite détecte une erreur de nom de champ, la clé écrite par le bouton a été temporairement changée de `vol_lstm_1j` à `vol_lstm_XX`.

- Le diff a été contrôlé avant le lancement.
- `test_bouton_lstm_stocke_la_prevision` a détecté l'anomalie : `ValueError: Invalid field 'vol_lstm_XX' on model 'cours.masi_vol'`.
- Odoo a rapporté `0 failed, 1 error(s) of 9 tests` : le test est classé comme erreur d'exécution plutôt que comme assertion échouée.
- La clé correcte `vol_lstm_1j` a ensuite été rétablie.
- La relance a donné `0 failed, 0 error(s) of 9 tests`.

### 1.5 Versions TensorFlow — attention aux environnements

| Environnement vérifié | TensorFlow | Keras |
|---|---:|---:|
| Conteneur Docker `web` | `2.21.0` | `3.12.4` |
| Environnement virtuel Windows utilisé pour les tests LSTM | `2.20.0` | `3.11.3` |
| Versions déclarées dans `requirements.txt` | `2.21.0` | `3.12.4` |

Le modèle `modeles/lstm_masi_meta.json` indique une version TensorFlow d'entraînement `2.21.0`. La suite d'équivalence a passé dans le virtualenv en `2.20.0`, et les versions dans Docker ont été vérifiées en `2.21.0` / `3.12.4`.

Sur cette machine Windows, l'installation globale de TensorFlow 2.21.0 a échoué au chargement de la DLL native. L'environnement virtuel avec TensorFlow 2.20.0 a, lui, exécuté les tests ciblés avec succès. Pour reproduire ces résultats, activer explicitement le virtualenv ; ne pas lancer les tests depuis le Python global. Avant de reconstruire le virtualenv à partir de `requirements.txt`, garder à l'esprit que cela installe la version 2.21.0 et vérifier que son import fonctionne sur la machine.

---

## 2. Relancer les tests

### 2.1 Environnement Python Windows

```powershell
.\venv_tf\Scripts\Activate.ps1
python -c "import tensorflow as tf, keras; print(tf.__version__, keras.__version__)"
```

Tests ciblés :

```powershell
python -m pytest -v tests/test_inference_sans_tf.py
python -m pytest -v tests/test_lstm_equivalence.py
python -m pytest -v tests/test_lstm_model.py
```

Le test d'équivalence nécessite TensorFlow fonctionnel, le modèle et les fichiers de données. Le test importe TensorFlow via `pytest.importorskip`; si TensorFlow est présent mais que sa DLL native ne peut pas se charger, la collecte peut échouer au lieu d'être ignorée.

### 2.2 Tests du module Odoo

Vérifier d'abord que Docker et la base sont disponibles :

```powershell
docker compose ps
```

Commande employée :

```powershell
docker compose exec web odoo -d projet_masi --db_host db --db_user odoo --db_password odoo -u cours_derives --test-enable --test-tags /cours_derives --stop-after-init --no-http
```

Résultat attendu : `0 failed, 0 error(s) of 9 tests when loading database 'projet_masi'`.

Lors du dernier lancement via `exec`, Odoo a signalé que le port HTTP était déjà utilisé par le serveur actif, mais les tests se sont tout de même terminés et ont produit le résultat attendu. Pour éviter ce message, arrêter le service web et lancer un conteneur temporaire, puis redémarrer le service :

```powershell
docker compose stop web
docker compose run --rm web odoo -d projet_masi --db_host db --db_user odoo --db_password odoo -u cours_derives --test-enable --test-tags /cours_derives --stop-after-init --no-http
docker compose start web
```

---

## 3. Points de vigilance

- **Interpréteur Python actif :** vérifier qu'il s'agit de `venv_tf\Scripts\python.exe` avant les tests qui importent TensorFlow.
- **DLL TensorFlow sous Windows :** si l'import échoue dans l'environnement global, utiliser le virtualenv vérifié ou traiter le problème de runtime Windows ; ne pas conclure à un échec du modèle à partir d'une DLL impossible à charger.
- **Versions :** les versions déclarées localement et celles de Docker sont actuellement alignées en `2.21.0` / `3.12.4`, mais le virtualenv ayant passé les tests ciblés est en `2.20.0` / `3.11.3`.
- **Équivalence :** si le test échoue, vérifier les métadonnées du modèle (`longueur=30`, `echelle`, `eps`), les fichiers d'entrée et l'alignement des dates. Ne pas élargir la tolérance sans comprendre l'écart.
- **Port Odoo :** une erreur `Address already in use` peut apparaître avec un serveur Odoo déjà actif ; vérifier le bilan final des tests et, au besoin, utiliser la procédure avec `stop`, `run --rm`, puis `start`.
- **Traductions Odoo :** les avertissements concernant l'absence de fichiers `fr.po` dans l'image ne sont pas les résultats des tests du module.
- **Test de régression :** ne pas laisser `vol_lstm_XX` dans le code. Vérifier le diff avant et après toute modification temporaire ; restaurer uniquement la ligne modifiée.

---

## 4. État Git et suite

- Le travail `test/integration-lstm` est fusionné dans `main`.
- Le commit présent est `90489e3` (`Fatima: tests d'integration LSTM et tests Odoo executes`).
- Le dépôt était propre avant la création de cette passation.
- Captures à préparer si elles sont demandées pour le rapport ou la PR :
  - `e8_pytest.png` : résultats pytest.
  - `e9_tests_odoo.png` : résultat Odoo `0 failed, 0 error(s) of 9 tests`.
  - Capture bonus : erreur volontaire `Invalid field 'vol_lstm_XX'`.

## 5. Références du projet

- `src/lstm_inference.py` — préparation et inférence LSTM.
- `tests/test_inference_sans_tf.py` — tests sans TensorFlow.
- `tests/test_lstm_equivalence.py` — équivalence avec les prévisions du notebook.
- `tests/test_lstm_model.py` — construction, sauvegarde et inférence du modèle.
- `odoo_addons/cours_derives/tests/test_masi_vol.py` — tests Odoo.
- `docs/passation_ingenieur_ia.md` — passation précédente.
- `docs/passation_dev_odoo_s5.md` — intégration Odoo S5.