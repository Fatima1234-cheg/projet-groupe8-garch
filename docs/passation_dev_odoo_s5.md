# Passation Développeuse Odoo, semaine 5

Auteure : Siham. Branche : `feature/odoo-bouton-lstm`.

## Ce qui est fait

- Import protégé de `quant.lstm_inference` et `quant.comparaison_io` dans `masi_vol.py` (le module reste installable sans TensorFlow).
- Nouveaux champs : `date_lstm`, `temps_lstm_ms`, `rmse/mae/qlike` GARCH et LSTM, `meilleur_modele` (calculé).
- Trois boutons dans le formulaire :
  - **Prévoir avec le LSTM** : inférence seule, stocke prévision, date et temps.
  - **Estimer GARCH + LSTM** : GARCH puis LSTM (bouton de démonstration).
  - **Charger la comparaison (test)** : lit `comparaison_modeles.csv`.
- Onglet « Comparaison GARCH / LSTM (test) » dans le formulaire.
- Montage Docker `./modeles:/mnt/modeles` ajouté.

## Ce qui reste

- Tests Odoo des boutons avec mocks (mission de Fatima).
- Captures e1 et e2 à intégrer au rapport.

## Mettre à niveau le module

1. Apps, chercher `cours_derives` (retirer le filtre « Applications »), Mettre à niveau.
   Si le bouton propose « Activer », le module n'est pas installé dans la base.
2. En ligne de commande (affiche l'erreur exacte) :
   `docker compose exec web odoo -d odoo_db --db_host db --db_user odoo --db_password odoo -u cours_derives --stop-after-init`
3. `docker compose restart web`, puis Ctrl+F5 dans le navigateur.
4. Après une modification du Python seul : `docker compose restart web` suffit.

## Tester les boutons

1. Menu Volatilité MASI (GARCH), ouvrir ou créer une estimation.
2. **Estimer GARCH + LSTM** : `vol_1j`, `vol_lstm_1j`, écart, date et temps sont remplis.
3. **Prévoir avec le LSTM** : le temps doit chuter (modèle déjà en mémoire).
4. **Charger la comparaison (test)** : l'onglet affiche RMSE, MAE, QLIKE et le meilleur modèle.
5. Renommer temporairement `modeles/lstm_masi.keras` : un message clair doit s'afficher. Remettre le nom ensuite.
6. Vérifier que les menus Forwards et Options s'ouvrent toujours.

Mesures relevées : 1er appel = 33 231,1 ms ; 2e appel = [à compléter] ms.
Résultats : vol_1j = 1,3522 %, vol_lstm_1j = 1,1893 %, écart = -0,1629.

## Pièges rencontrés

- **Incompatibilité Keras** : le modèle sauvegardé avec Keras 3.14.0 ne se recharge pas
  dans Docker (Keras 3.12.4). Symptôme : `Unrecognized keyword arguments passed to Dense:
  {'quantization_config': None}`. `tf_version` identique (2.21.0) ne suffit pas.
  Diagnostic : lire `metadata.json` dans l'archive `.keras`
  (`python -c "import zipfile; print(zipfile.ZipFile('modeles/lstm_masi.keras').read('metadata.json').decode())"`).
  `keras==3.14.0` est refusé par pip avec TensorFlow 2.21.0.
  Solution : réentraînement avec `tensorflow-cpu==2.21.0` et `keras==3.12.4`
  (notebooks 04 puis 05), version figée dans `requirements.txt`.
- **Montage manquant** : `./modeles:/mnt/modeles` absent de `docker-compose.yml`, donc
  « Fichier du modèle introuvable ». Corriger puis `docker compose up -d`.
- **Premier clic lent** (environ 33 s) : chargement de TensorFlow et du modèle. Normal.
- **Chemins** : `/mnt/data/...` est le chemin dans le conteneur, pas sur le PC.
- **Copier-coller depuis le PDF** : espaces perdus et apostrophes typographiques,
  à retaper ou corriger.
- **Base vide** : « Activer » au lieu de « Mettre à niveau » signifie module non
  installé dans la base `odoo_db`.
- vol_1j (GARCH) et vol_lstm_1j n'ont pas la même définition (volatilité conditionnelle
  contre écart-type glissant sur 5 jours) : un écart n'est pas une erreur.