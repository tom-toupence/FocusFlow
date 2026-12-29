# La ville de nuit sous la pluie (nouvelle landing)

Scène Blender photoréaliste rendue avec Cycles. Image de référence :
`docs/landing-ville/etape-3.jpg`. Sources et licences :
`docs/landing-ville/sources-et-licences.md`.

Les modèles téléchargés et les fichiers `.blend` pèsent plusieurs Go : ils
restent hors du dépôt, dans `VILLE_TRAVAIL` (par défaut `~/ville-travail`).

```bash
export VILLE_TRAVAIL="$HOME/ville-travail"
bash scripts/ville/construire.sh                                    # tout télécharger et préparer
S="$PWD/scripts/ville"; cd "$VILLE_TRAVAIL/tokyo"; P=../venv/bin/python
$P $S/ville.py $PWD/essai.exr l=1280 ht=720 n=12 exr=1              # essai : 1 minute
$P $S/ville.py $PWD/finale.exr l=2560 ht=1440 n=96 seuil=.015 exr=1 # image finale : 28 min 16 s sur 4 cœurs
$P $S/post.py finale.exr finale.jpg                                 # développement photo
```

## La séquence

Une trentaine de vraies images suffit pour tout le trajet : les images
intermédiaires sont recalculées à partir de la profondeur des prises voisines.
Les lumières se règlent après le rendu, sans rien recalculer.

```bash
$P $S/ville.py $PWD/cles l=960 ht=540 n=16 exr=1 seq=31   # 31 vraies images le long du trajet : 19 min
$P $S/sequence.py debruite cles                           # nettoie chaque calque de lumière
$P $S/sequence.py images cles images n=600                # 600 images : 8 min avec part=0/4 à 3/4 en parallèle
ffmpeg -framerate 30 -i images/%04d.jpg -c:v libx264 -crf 20 -pix_fmt yuv420p -movflags +faststart apercu.mp4
```

Le trajet de la caméra est dans `plan.py` (`TRAJET`), le moment où chaque
lumière s'allume dans `sequence.py` (`DEBUT`, `fenetres`, `ciel`, `nappe`).
`images … t=0,.5,1` ne sort que quelques instants, `part=0/4` partage le
travail entre plusieurs processus.

Fidélité mesurée en 640 × 360 : une image recalculée s'écarte d'un vrai rendu de
10,1 sur 255, autant que deux vrais rendus entre eux (9,9, le bruit). Trois prises
sont mélangées par image pour que la netteté reste constante (±1 %).

`controle.py images` vérifie que la lumière monte sans à-coup et sans éclairs
(moins de 3 par seconde). `musique.py` montre la dernière prise qui réagit à une
boucle lo-fi fabriquée par le script : l'immeuble d'angle suit les basses, ses
voisins les médiums, le fond les aigus.

En pleine qualité (`l=1600 ht=900 n=32`), une prise demande 3 min 41 sur 4 cœurs :
environ 2 h 30 pour toute la séquence, montage compris.

## Repères

Réseau : `api.polyhaven.com`, `dl.polyhaven.org`, `api.sketchfab.com`,
`media.sketchfab.com`. La clé Sketchfab n'est jamais dans le code, elle est
ajoutée par le secret réseau de l'environnement. Le script refuse tout modèle
qui n'est ni CC-BY ni CC0. Avant d'ajouter un modèle, passer aussi
`licences.py` : il signale ceux que leur auteur a marqués « NoAI ».

| Fichier | Rôle |
|---|---|
| `ville.py` | assemblage : immeubles, circulation, foule, lumières, ciel, caméra, rendu |
| `plan.py`, `sol.py`, `rail.py`, `mobilier.py` | plan des rues, sol mouillé, viaduc et trains, mobilier urbain |
| `immeuble.py`, `prep_com.py`, `nuit.py` | immeubles à enseignes et pièces visibles derrière les vitres |
| `prep_*.py`, `masques.py`, `livrees.py` | conversion des modèles téléchargés |
| `enseignes*.py`, `ecrans_ville.py`, `pubs.py`, `pubtexte.py` | enseignes, affiches et images d'écrans |
| `post.py` | brume, pluie, halo, réglages photo, AgX, grain |
| `sequence.py` | débruitage par calque, minutage des lumières, images intermédiaires |
| `compare.py` | comparer une image à la photo de référence |

Options utiles de `ville.py` : `pos`, `inc`, `lacet`, `f` pour la caméra,
`zone=x0,y0,x1,y1` pour ne rendre qu'un détail, `blend=chemin` pour enregistrer
la scène. Le fichier EXR contient 16 calques de lumière séparés : fenêtres, grand
magasin, enseignes (angle, droite, avenue, gauche, loin), écrans (angle, autres),
rue (carrefour, gare, loin), véhicules, train, balises, ciel. La passe `ordre`
donne à chaque pièce et à chaque enseigne son tour d'allumage.
