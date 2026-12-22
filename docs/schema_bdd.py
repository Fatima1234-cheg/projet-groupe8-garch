"""Genere docs/schema_bdd.png : schema des modeles Odoo du projet (a executer depuis docs/ ou la racine).

Les champs ci-dessous ont ete verifies avec la sortie de odoo shell (guide S6, etape 1.4).
Dependances : matplotlib.
"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

NAVY, OR, GRIS = "#14325C", "#C8963E", "#f3f6fa"

# (marqueur, texte) : "c" = champ calcule stocke, "n" = calcule non stocke,
# "" = champ stocke, "r" = relation
MASI_VOL = [
    ("", "name (calculé), indice, fichier_csv, fenetre, distribution"),
    ("", "state, date_estimation, date_debut, date_fin, nb_observations"),
    ("", "mu, omega, alpha, beta, nu                       [GARCH]"),
    ("", "vol_1j, vol_5j, vol_10j                          [prévisions]"),
    ("", "seuil_faible, seuil_eleve, rang_percentile"),
    ("c", "persistance, stationnaire, variance_long_terme, vol_long_terme"),
    ("c", "vol_annualisee, regime"),
    ("n", "gauge_max, jauge_html  (calculés, non stockés)"),
    ("", "vol_lstm_1j, date_lstm, temps_lstm_ms            [LSTM]"),
    ("c", "ecart_garch_lstm"),
    ("", "rmse_*, mae_*, qlike_*  (garch, lstm)           [comparaison]"),
    ("c", "meilleur_modele"),
    ("r", "ligne_ids : One2many -> cours.masi_vol.ligne"),
]
LIGNE = [
    ("r", "masi_vol_id : Many2one (N → 1)"),
    ("", "date : Date"),
    ("", "type : historique / prévision"),
    ("", "volatilite : Float (%/jour)"),
]
# A verifier avec : env['ir.model'].search([('model','like','cours.')]).mapped('model')
TP0 = ["cours.forward", "cours.option", "cours.portfolio"]


def boite(ax, x, y, w, titre, lignes, hauteur_ligne=0.43):
    h = 0.75 + hauteur_ligne * len(lignes)
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc="white", ec=NAVY, lw=1.6))
    ax.add_patch(FancyBboxPatch((x, y - 0.65), w, 0.65, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=NAVY, ec=NAVY))
    ax.text(x + w / 2, y - 0.33, titre, ha="center", va="center", color="white",
            fontsize=12.5, weight="bold")
    for i, (m, t) in enumerate(lignes):
        yy = y - 0.65 - hauteur_ligne * (i + 0.6)
        if m == "c":
            ax.add_patch(plt.Rectangle((x + 0.05, yy - 0.19), w - 0.1, 0.38, fc="#fdf3df", ec="none"))
            ax.text(x + 0.15, yy, "⚙", fontsize=9, color=OR, va="center")
        if m == "r":
            ax.add_patch(plt.Rectangle((x + 0.05, yy - 0.19), w - 0.1, 0.38, fc="#e4ebf5", ec="none"))
            ax.text(x + 0.15, yy, "↔", fontsize=10, color=NAVY, va="center")
        if m == "n":
            ax.add_patch(plt.Rectangle((x + 0.05, yy - 0.19), w - 0.1, 0.38, fc="#eeeeee", ec="none"))
            ax.text(x + 0.15, yy, "ƒ", fontsize=10, color="#555", va="center")
        ax.text(x + 0.5, yy, t, fontsize=9.2, va="center", family="DejaVu Sans")
    return y - h


def main():
    fig, ax = plt.subplots(figsize=(16, 8.6))
    ax.set_xlim(0, 16); ax.set_ylim(0, 8.6); ax.axis("off")
    ax.text(0.2, 8.3, "Schéma de la base de données – module cours_derives", fontsize=16,
            weight="bold", color=NAVY)
    ax.text(0.2, 7.95, "Projet 8 : volatilité du MASI/MADEX (GARCH, LSTM) – Groupe 8", fontsize=10.5, color="#555")

    # TP 0
    ax.add_patch(FancyBboxPatch((0.2, 3.9), 2.9, 3.4, boxstyle="round,pad=0.02,rounding_size=0.12",
                                fc=GRIS, ec="#8a97ad", lw=1.2, ls="--"))
    ax.text(1.65, 7.0, "Modèles du TP 0", ha="center", fontsize=11.5, weight="bold", color="#555")
    ax.text(1.65, 6.68, "(inchangés)", ha="center", fontsize=9.5, color="#555")
    for i, n in enumerate(TP0):
        ax.add_patch(FancyBboxPatch((0.45, 5.85 - i * 0.7), 2.4, 0.5, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc="white", ec="#8a97ad"))
        ax.text(1.65, 6.1 - i * 0.7, n, ha="center", va="center", fontsize=10)

    # modeles du projet
    boite(ax, 4.0, 7.5, 7.4, "cours.masi_vol", MASI_VOL)
    boite(ax, 12.2, 7.5, 3.6, "cours.masi_vol.ligne", LIGNE)

    # relation ligne -> masi_vol (N-1)
    ax.annotate("", xy=(11.4, 6.59), xytext=(12.2, 6.59),
                arrowprops=dict(arrowstyle="-|>", color=OR, lw=2))
    ax.text(11.8, 6.78, "N", ha="center", fontsize=10, color=OR, weight="bold")
    ax.text(11.6, 6.28, "1", ha="center", fontsize=10, color=OR, weight="bold")

    # legende
    ax.add_patch(plt.Rectangle((0.2, 0.95), 0.35, 0.28, fc="#fdf3df", ec="#ddd"))
    ax.text(0.65, 1.09, "⚙ champ calculé stocké (@api.depends)", va="center", fontsize=9.5)
    ax.add_patch(plt.Rectangle((0.2, 0.55), 0.35, 0.28, fc="#eeeeee", ec="#ddd"))
    ax.text(0.65, 0.69, "ƒ champ calculé non stocké", va="center", fontsize=9.5)
    ax.add_patch(plt.Rectangle((0.2, 0.15), 0.35, 0.28, fc="#e4ebf5", ec="#ddd"))
    ax.text(0.65, 0.29, "↔ relation entre modèles", va="center", fontsize=9.5)
    ax.text(15.8, 0.3, "Champs système Odoo (id, create_uid, create_date, write_uid, write_date) non représentés",
            ha="right", fontsize=8.5, color="#555")
    ax.text(15.8, 0.05, "Même dossier d'addons que le TP 0 (règle d'or n°4)", ha="right", fontsize=9.5, color="#555")

    dossier = os.path.dirname(os.path.abspath(__file__))
    sortie = os.path.join(dossier, "schema_bdd.png")
    fig.savefig(sortie, dpi=170, bbox_inches="tight")
    print("Ecrit :", sortie)


if __name__ == "__main__":
    main()