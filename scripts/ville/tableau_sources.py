# Tableau des modeles utilises, tire des fichiers license.txt fournis avec chaque modele.  python -I tableau_sources.py dossier_sk
import re, sys, glob
OU = [("106e7985", "grand magasin « 夜空百貨店 » à gauche"),
 ("1f341f82", "immeubles de bureaux"), ("dcf171dc", "immeubles de bureaux"), ("2dd3bdd5", "immeubles de bureaux"), ("be7583ca", "immeubles de bureaux"), ("38dbab09", "immeubles de bureaux"), ("3461ee8c", "immeubles de bureaux"), ("4d2c3f34", "tour brune à droite du carrefour, immeubles de bureaux"),
 ("9e891744", "immeubles d'habitation"), ("2aaa4c5f", "immeubles d'habitation"), ("168f378f", "immeubles d'habitation"),
 ("28941f01", "tours à l'horizon"), ("99f42491", "tours à l'horizon"), ("14e3d574", "tours à l'horizon"), ("9359c415", "tours à l'horizon"), ("f2779648", "tour claire à l'horizon"), ("f8c0a550", "tour, hors cadre pour l'instant"), ("b3e16399", "tour, hors cadre pour l'instant"),
 ("384d3605", "ville au loin, relevé réel (données PLATEAU du ministère japonais du Territoire)"), ("b0035b87", "gratte-ciel au loin"), ("9f0343af", "gratte-ciel au loin"),
 ("53535fc3", "ventilation des toits"), ("6dfa32e7", "ventilation des toits"), ("0bf1acaa", "ventilation des toits"), ("b287991d", "climatiseurs des toits"),
 ("4fe76fde", "les passants (environ 2 200)"), ("68501b63", "arbres"), ("22e9a2da", "arbres"),
 ("050e8acd", "les bus : volumes seulement, livrées redessinées"), ("3ef45274", "les taxis"), ("1d942e1a", "la plupart des voitures"), ("09d718c9", "camionnette"), ("663a0953", "camions"), ("3be03b6a", "camions"), ("0203f5e1", "petit utilitaire"), ("9c23175b", "monospace"),
 ("3c4d5058", "pelleteuses du chantier"), ("e4e3b7fd", "bureaux de chantier"), ("d7b800df", "conteneurs bleus")]
print("| Modèle | Auteur | Licence | Où dans l'image |\n|---|---|---|---|")
for p, ou in OU:
    t = open(f"{sys.argv[1]}/{p}_gltf/license.txt", encoding="utf8").read(); c = lambda k: re.search(rf"\* {k}:\s*(.+)", t).group(1).strip(); l = c("license type").split(" ")[0]
    assert l in ("CC-BY-4.0", "CC0-1.0"), (p, l); print(f"| [{c('title').replace('[', '(').replace(']', ')').replace('|', '/')}]({c('source')}) | {re.sub(r' .https.*', '', c('author'))} | {l} | {ou} |")
