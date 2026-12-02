{
    "name": "Cours - Produits derives",
    "version": "17.0.1.0.0",
    "summary": "Forwards, options, portefeuille et volatilite MASI (GARCH)",
    "author": "Groupe 8",
    "category": "Finance",
    "depends": ["base"],
    "data": [
        "security/ir.model.access.csv",
        "views/derives_views.xml",
        # "views/masi_vol_views.xml",   # décommenter quand Touria aura mergé
    ],
    "demo": ["data/demo.xml"],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}