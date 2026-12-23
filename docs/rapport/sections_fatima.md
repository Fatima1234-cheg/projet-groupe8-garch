# Sections attribuees a Fatima

## 4. Implementation Python et tests

L'implementation Python est separée en fonctions specialisees. Le notebook 02 estime le GARCH(1,1)
sur les 1983 observations d'entraînement. Avec une distribution Student, il obtient omega = 0.0489,
alpha = 0.1836 et beta = 0.7282. La persistance vaut 0.9117 et l'hypothese de stationnarité est vérifiée.
La variance de long terme vaut 0.5537, soit une volatilité de long terme d'environ 0.7441 % par jour.
Ces valeurs viennent du notebook `02_modele_python.ipynb`.

Le notebook 03 vérifie que le même calcul est disponible au service utilise par Odoo. Sur la fenêtre
service de 1000 observations, il reporte omega = 0.1155, alpha = 0.4379, beta = 0.5244 et nu = 3.8317.
Les prévisions de volatilité sont 1.3522 %, 3.0969 % et 4.4925 % respectivement à 1, 5 et 10 jours.

Les tests Python contrôlent les fonctions de préparation, les contraintes GARCH, les métriques,
les services, l'inférence LSTM et la cohérence du dépôt. Les tests de l'inférence independante de
TensorFlow vérifient les formes, les erreurs d'entrée, la post-transformation exponentielle et la
positivité des prévisions. Dans l'environnement virtuel vérifié pendant la S5, le test d'équivalence
avec les prévisions du notebook 04 réussit avec une tolérance relative de 1e-3.

Les tests de cohérence ajoutés en S6 vérifient les champs du manifeste, les fichiers cités,
les droits d'accès, l'absence de `__pycache__` suivi par Git, la présence du modèle et des métadonnées
LSTM, ainsi que la présence de la commande Docker dans le README. Ils donnent 6 tests réussis sur 6.
Le test Odoo complet sur base vierge reste documenté dans `scripts/verifier_installation.sh`.

## 6. IA : LSTM et protocole

Le LSTM reçoit deux variables sur des fenêtres chronologiques de 30 jours : le rendement et sa valeur
absolue. Il prédit la cible logarithmique du proxy d'ecart-type mobile sur cinq jours. L'ensemble
contient 2449 fenêtres après préparation : 1661 observations d'entraînement, 292 de validation et
496 de test. La normalisation utilise uniquement les rendements du train. La validation reste
chronologique et indépendante du jeu de test.

L'entraînement unique du notebook 04 utilise la graine 42. Il obtient un RMSE de 0.2527, un MAE
de 0.1614 et un QLIKE de 0.3160. La persistance obtient respectivement 0.2873, 0.1818 et 0.3652.
Le modèle LSTM améliore donc le RMSE et le MAE de l'entraînement unique, tandis que le GARCH
reste meilleur au critère QLIKE. Les écart-types observés entre les prévisions LSTM et le proxy sont
respectivement 0.5416 et 0.6118.

Pour mesurer la robustesse, le notebook 07 réentraîne le modèle avec cinq graines : 0, 1, 2, 3 et 4.
Les moyennes obtenues sont RMSE = 0.248521, MAE = 0.163603 et QLIKE = 0.255924. Les écarts-types
sont 0.006505, 0.005919 et 0.016658.

Le nombre de graines pour lequel le LSTM bat GARCH ou la persistance dépend de la métrique :

| Comparaison | RMSE | MAE | QLIKE |
|---|---:|---:|---:|
| LSTM contre GARCH | 5/5 | 5/5 | 3/5 |
| LSTM contre persistance | 5/5 | 5/5 | 5/5 |

Le résultat unique du notebook 04 est proche de la moyenne des cinq graines pour le RMSE et le MAE.
Les avantages du LSTM sur GARCH en RMSE et MAE sont donc observés pour toutes les graines.
Le QLIKE reste moins stable : GARCH est meilleur pour deux graines sur cinq dans cette comparaison
sur les mêmes jeux de données.

Les écarts-types des trois métriques restent faibles devant les écarts observés avec GARCH et la
persistance. Ils ne permettent pas cependant de conclure à une reproductibilité parfaite : deux
exécutions avec la même graine peuvent varier légèrement selon les threads et la version TensorFlow.
