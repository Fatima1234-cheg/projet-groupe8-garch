# Correspondance formules ↔ champs Odoo (cours.masi_vol)

| Champ Odoo | Type | Origine | Formule du polycopié |
|---|---|---|---|
| omega, alpha, beta, mu, nu | stocké (bouton) | estimation `arch` | $\sigma_t^2 = \omega + \alpha\,\varepsilon_{t-1}^2 + \beta\,\sigma_{t-1}^2$ |
| persistance | calculé | α + β | $\alpha + \beta$ |
| stationnaire | calculé | conditions du modèle | $\omega>0,\ \alpha,\beta\ge 0,\ \alpha+\beta<1$ |
| variance_long_terme | calculé | ω / (1 − α − β) | $V_L = \dfrac{\omega}{1-\alpha-\beta}$ |
| vol_long_terme | calculé | racine de V_L | $\sqrt{V_L}$ (en %/jour) |
| vol_1j, vol_5j, vol_10j | stocké (bouton) | prévision GARCH | $E[\sigma_{t+h}^2] = V_L + (\alpha+\beta)^{h-1}(\sigma_{t+1}^2 - V_L)$ ; $\sigma(h)=\sqrt{\sum_{k=1}^{h} E[\sigma_{t+k}^2]}$ |
| vol_annualisee | calculé | σ_jour × √252 | $\sigma_{ann} = \sigma_{jour}\sqrt{252}$ |
| seuil_faible, seuil_eleve | stocké (bouton) | percentiles 25 % et 75 % de la vol. conditionnelle | seuils de régime |
| regime | calculé | vol_1j comparée aux seuils | faible / modérée / élevée |
| rang_percentile | stocké (bouton) | part de l'historique sous vol_1j | alimente la jauge |

## Remarque
Les champs « stockés (bouton) » sont remplis par `action_recuperer_donnees()` ;
les champs « calculés » se recalculent seuls via `@api.depends`.
On ne ré-estime jamais à l'ouverture du formulaire.