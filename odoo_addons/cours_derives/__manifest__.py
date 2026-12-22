{
    "name": "Cours - Produits derives",
    "version": "17.0.1.2.0",
    "summary": "Forwards, options, portefeuille et volatilite MASI (GARCH)",
    "author": "Groupe 8",
    "category": "Finance",
    "depends": ["base"],
    "data": [
        "security/ir.model.access.csv",
        "views/derives_views.xml",
        "views/masi_vol_views.xml",
    ],
    "demo": ["data/demo.xml", "data/demo_masi_vol.xml"],
    "installable": True,
    "application": True,
    "license": "LGPL-3",
}