#!/usr/bin/env bash
# Verifie l'installation du module sur une base VIERGE.
# ATTENTION : "docker compose down -v" supprime les volumes Docker du projet (toutes les bases).
set -e

docker compose down -v
docker compose build
docker compose run --rm web odoo -d verif_vierge -i cours_derives --test-enable --test-tags /cours_derives --stop-after-init 2>&1 |
     tee installation_vierge.log

echo "--- Lignes a examiner (ERROR / CRITICAL / FAIL) :"
grep -E "ERROR|CRITICAL|FAIL" installation_vierge.log || echo "Aucune erreur detectee."
docker compose up -d
