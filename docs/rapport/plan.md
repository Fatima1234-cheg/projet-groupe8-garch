# Plan du rapport (80 % en S6)

| Section | Responsable | Etat | Source des chiffres |
|---|---|---|---|
| 1. Introduction et objectifs | Chayma | a faire | cahier des charges |
| 2. Theorie : GARCH(1,1), hypotheses | Siham | a faire | docs/formules_garch.md |
| 3. Donnees : MASI, nettoyage, tests | Touria | a faire | notebook 01 |
| 4. Implementation Python et tests | Fatima | redige | notebooks 02-03, pytest |
| 5. Integration Odoo | Siham | a faire | captures e1, e2 |
| 6. IA : LSTM et protocole | Fatima | redige | notebooks 04 et 07 |
| 7. Resultats et reactivite aux chocs | Touria et Fatima | redige, relire | notebooks 05-07 |
| 8. Organisation et planification | Chayma | a faire | Gantt, rotation, git log |
| 9. Limites et perspectives | Chayma | a faire | decisions S4 et S5 |

## Limites
- Proxy partiellement connu des modeles
- LSTM entraine directement sur le proxy d'evaluation
- Volatilite GARCH et cible LSTM : definitions differentes
- Jours feries marocains ignores
- Un seul indice si le MADEX n'est pas traite
