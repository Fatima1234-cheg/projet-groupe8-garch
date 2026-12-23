"""Controle de coherence du depot (sans Odoo) : manifeste, droits d'acces, fichiers du modele IA."""
import ast
import csv
import glob
import os
import re
import subprocess

import pytest

RACINE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MODULE = os.path.join(RACINE, 'odoo_addons', 'cours_derives')

pytestmark = pytest.mark.skipif(not os.path.isdir(MODULE), reason='module cours_derives absent')


def _manifeste():
    with open(os.path.join(MODULE, '__manifest__.py'), encoding='utf-8') as f:
        return ast.literal_eval(f.read())


def test_champs_du_manifeste():
    m = _manifeste()
    for cle in ('name', 'version', 'summary', 'author', 'depends', 'data', 'license'):
        assert m.get(cle), 'Manifeste : champ manquant ou vide : %s' % cle
    assert m.get('installable', True) is True
    assert m['version'].startswith('17.0.'), 'La version doit commencer par 17.0.'


def test_fichiers_du_manifeste_existent():
    m = _manifeste()
    for cle in ('data', 'demo'):
        for chemin in m.get(cle, []):
            assert os.path.exists(os.path.join(MODULE, chemin)), 'Fichier cite dans le manifeste mais absent : ' + chemin


def test_un_droit_d_acces_par_modele():
    noms = set()
    for fichier in glob.glob(os.path.join(MODULE, 'models', '*.py')):
        with open(fichier, encoding='utf-8') as f:
            noms |= set(re.findall(r"^\s*_name\s*=\s*['\"]([\w.]+)['\"]", f.read(), re.M))
    assert noms, 'Aucun modele (_name) trouve dans models/'
    with open(os.path.join(MODULE, 'security', 'ir.model.access.csv'), encoding='utf-8') as f:
        ids = {ligne['model_id:id'] for ligne in csv.DictReader(f)}
    for nom in sorted(noms):
        attendu = 'model_' + nom.replace('.', '_')
        assert attendu in ids, 'Aucun droit d\'acces pour le modele %s (%s)' % (nom, attendu)


def test_pas_de_pycache_suivi_par_git():
    try:
        sortie = subprocess.run(['git', 'ls-files'], cwd=RACINE, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        pytest.skip('git indisponible ou dossier hors depot')
    suivis = [l for l in sortie.splitlines() if '__pycache__' in l or l.endswith('.pyc')]
    assert not suivis, 'Fichiers parasites suivis par Git : %s' % suivis[:5]


def test_modele_ia_present():
    for nom in ('lstm_masi.keras', 'lstm_masi_meta.json'):
        assert os.path.exists(os.path.join(RACINE, 'modeles', nom)), 'modeles/%s absent du depot' % nom


def test_readme_utile():
    chemin = os.path.join(RACINE, 'README.md')
    assert os.path.exists(chemin)
    texte = open(chemin, encoding='utf-8').read().lower()
    assert 'docker compose up' in texte, 'README : indiquer la commande de lancement'
    assert len(texte) > 400, 'README trop court'
