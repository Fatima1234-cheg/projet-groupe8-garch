"""Génère docs/gantt_realise.png à partir de docs/gantt_source.xlsx."""
import os
import zipfile
import xml.etree.ElementTree as ET

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt


CHEMIN_XLSX = os.path.join(os.path.dirname(__file__), "gantt_source.xlsx")
CHEMIN_PNG = os.path.join(os.path.dirname(__file__), "gantt_realise.png")


def _semaine_num(code):
    """Convertit 'S1'..'S7' en entier 1..7."""
    return int(str(code).strip().lstrip("Ss"))


def lire_taches(chemin_xlsx):
    """Lit les lignes de la première feuille du classeur Excel (sans openpyxl)."""
    with zipfile.ZipFile(chemin_xlsx, "r") as z:
        strings = []
        if "xl/sharedStrings.xml" in z.namelist():
            root_s = ET.fromstring(z.read("xl/sharedStrings.xml"))
            for si in root_s:
                strings.append(
                    "".join(t.text or "" for t in si.iter() if t.tag.endswith("}t"))
                )
        ws = ET.fromstring(z.read("xl/worksheets/sheet1.xml"))

    lignes = []
    for row in ws.iter():
        if not row.tag.endswith("}row"):
            continue
        vals = {}
        for c in row:
            ref = c.attrib.get("r", "")
            col = "".join(ch for ch in ref if ch.isalpha())
            ctype = c.attrib.get("t")
            v = None
            for ch in c:
                if ch.tag.endswith("}v"):
                    v = ch.text
            if ctype == "s" and v is not None:
                v = strings[int(v)]
            elif ctype == "inlineStr":
                v = "".join(x.text or "" for x in c.iter() if x.tag.endswith("}t"))
            vals[col] = v or ""
        lignes.append(vals)

    taches = []
    for vals in lignes[1:]:
        if not vals.get("A"):
            continue
        taches.append({
            "tache": vals.get("A", ""),
            "phase": vals.get("B", ""),
            "responsable": vals.get("C", ""),
            "debut": _semaine_num(vals.get("D", "S1")),
            "fin": _semaine_num(vals.get("E", "S1")),
            "statut": vals.get("F", "À faire"),
        })
    return taches


def tracer_gantt(taches, chemin_png):
    """Trace le diagramme de Gantt réalisé dans le style de gantt_realise_s5.png."""
    n = len(taches)
    fig, ax = plt.subplots(figsize=(13, max(9.5, 0.34 * n)))

    couleurs = {
        "Fait": "#6aa84f",
        "En cours": "#f1c232",
        "À faire": "#cfd8dc",
    }

    for idx, t in enumerate(taches):
        x0 = t["debut"] - 0.5
        largeur = (t["fin"] - t["debut"]) + 1.0
        statut = t["statut"]
        couleur = couleurs.get(statut, "#cfd8dc")
        hatch = "///" if statut == "À faire" else None
        edge = "#78909c" if statut == "À faire" else "none"

        ax.barh(
            idx,
            largeur,
            left=x0,
            height=0.58,
            color=couleur,
            edgecolor=edge,
            hatch=hatch,
            linewidth=0.8,
        )
        ax.text(
            x0 + largeur + 0.08,
            idx,
            t["responsable"],
            va="center",
            ha="left",
            fontsize=8.5,
            color="#222222",
        )

    # Ligne verticale de rotation des rôles à la fin de S4
    ax.axvline(4.5, color="#1f4e78", linestyle="--", linewidth=1.3)
    ax.text(
        4.5,
        -0.8,
        "Rotation des rôles (fin S4)",
        color="#1f4e78",
        ha="center",
        va="bottom",
        fontsize=9.5,
        fontweight="bold",
    )

    ax.set_yticks(range(n))
    ax.set_yticklabels([t["tache"] for t in taches], fontsize=8.5)
    ax.invert_yaxis()

    semaines = sorted({t["debut"] for t in taches} | {t["fin"] for t in taches})
    max_s = max(semaines) if semaines else 7
    ax.set_xticks(range(1, max_s + 1))
    ax.set_xticklabels([f"S{s}" for s in range(1, max_s + 1)], fontsize=9.5)
    ax.set_xlim(0.3, max_s + 1.0)
    ax.set_ylim(n - 0.2, -1.4)

    ax.set_title("Gantt réalisé (S1 à S6 — S7 à faire)", fontsize=12, pad=12)
    ax.grid(axis="x", linestyle=":", alpha=0.45)

    nb_fait = sum(1 for t in taches if t["statut"] == "Fait")
    nb_afaire = sum(1 for t in taches if t["statut"] == "À faire")
    legendes = [
        mpatches.Patch(color="#6aa84f", label=f"Fait ({nb_fait})"),
        mpatches.Patch(facecolor="#cfd8dc", edgecolor="#78909c", hatch="///",
                       label=f"À faire ({nb_afaire})"),
    ]
    ax.legend(handles=legendes, loc="lower left", frameon=True, fontsize=8.5)

    plt.tight_layout()
    plt.savefig(chemin_png, dpi=150)
    plt.close(fig)


if __name__ == "__main__":
    taches = lire_taches(CHEMIN_XLSX)
    tracer_gantt(taches, CHEMIN_PNG)
    print(f"Gantt genere : {CHEMIN_PNG} ({len(taches)} taches)")
