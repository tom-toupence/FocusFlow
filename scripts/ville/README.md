# Rue de Tokyo sous la pluie (nouvelle landing)

Scène Blender photoréaliste rendue avec Cycles. Image de référence :
`docs/landing-ville/etape-3.jpg`. Sources et licences :
`docs/landing-ville/sources-et-licences.md`.

Les modèles téléchargés et les fichiers `.blend` pèsent plusieurs Go : ils
restent hors du dépôt, dans `VILLE_TRAVAIL` (par défaut `~/ville-travail`).

```bash
bash scripts/ville/construire.sh          # tout télécharger et reconstruire scene.blend
S="$PWD/scripts/ville"; cd "${VILLE_TRAVAIL:-$HOME/ville-travail}/ville"; P=../venv/bin/python
$P $S/rexr.py scene.blend $PWD/image.exr 960 12 1        # essai rapide : largeur, échantillons, brume
$P $S/rexr.py scene.blend $PWD/image.exr 1920 128 1      # qualité finale (36 min 43 s sur 4 cœurs)
$P $S/post.py image.exr $PWD/image.jpg grain=.8 "look=AgX - High Contrast"
```

Réseau : `api.polyhaven.com`, `dl.polyhaven.org`, `api.sketchfab.com`,
`media.sketchfab.com`. La clé Sketchfab n'est jamais dans le code, elle est
ajoutée par le secret réseau de l'environnement. Le script refuse tout modèle
qui n'est ni CC-BY ni CC0.

| Fichier | Rôle |
|---|---|
| `scene.py` | la scène : sol mouillé, rue, lumières, passants, caméra |
| `viaduc.py`, `devanture.py`, `angle.py` | viaduc riveté, izakaya, immeuble de droite |
| `base.py`, `chemins.py` | repères de la rue, matières, caissons lumineux, dossiers |
| `enseignes.py`, `tissus.py`, `ens_angle.py`, `marquage.py`, `pubs.py`, `pubtexte.py` | enseignes, affiches, marquages au sol, écrans publicitaires |
| `prep_*.py`, `hkgen.py`, `vues_int.py`, `atlas_int.py`, `polices.py` | conversion des modèles, intérieurs derrière les fenêtres, polices |
| `rexr.py` | rendu EXR ; `zone=x0,x1,y0,y1` pour un détail, `groupes=1` pour sortir les lumières en calques |
| `post.py` | pluie, halo, vignettage, AgX, grain |
| `pickv.py` | retrouver l'objet sous un pixel de l'image |

Repères : caméra en (-19,5 ; 5,2 ; 1,6), à hauteur d'œil, 35 mm, f/1,6. La
petite rue est à -28°, le viaduc à -64°. Groupes de lumière : izakaya,
enseignes, écrans, phares, lampes, ville, ciel.
