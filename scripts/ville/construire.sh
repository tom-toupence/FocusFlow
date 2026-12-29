#!/usr/bin/env bash
# Reconstruit la ville de la landing : telechargements, enseignes, bibliotheques de modeles
# Usage : bash scripts/ville/construire.sh   (dossier de travail : VILLE_TRAVAIL, par defaut ~/ville-travail)
set -euo pipefail
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export VILLE_TRAVAIL="${VILLE_TRAVAIL:-$HOME/ville-travail}" PYTHONHASHSEED=0
R="$VILLE_TRAVAIL"; P="$R/venv/bin/python"; mkdir -p "$R/assets/polices" "$R/ville/ens" "$R/tokyo/tex"
etape() { echo "== $*"; }

etape "Blender en module Python"
[ -x "$P" ] || uv venv --python 3.13 "$R/venv"
uv pip install -q --python "$P" bpy==5.3.1 pillow scipy fonttools brotli OpenEXR opencv-python-headless

etape "Poly Haven (CC0)"
cd "$R/assets"
python3 "$ICI/telecharger_polyhaven.py" 4k shanghai_bund asphalt_02 concrete_pavers concrete_tiles_02
python3 "$ICI/telecharger_polyhaven.py" 2k box_profile_metal_sheet brown_brick_02 concrete_wall_008 dark_brick_wall \
  factory_brick metal_plate_02 patterned_concrete_pavers boombox portable_cassette_player

etape "Sketchfab (CC-BY 4.0)"
python3 "$ICI/telecharger_sketchfab.py" gltf \
  1f341f8261af4fb6a0dc910c2aae37a6 dcf171dca9174000a0fa8d44660253d0 2dd3bdd5e0724eb1b1025a922fa754cf be7583ca46f5411d8921ac85d8c33f3f \
  38dbab09788c4121bee3837e442d7d0f 3461ee8c13184a6bb3942ee552059235 4d2c3f3450ef4e849056b88b49873ce2 9e891744efb04f359c88aaed25c0b53f \
  2aaa4c5fb7c24e829973ea4576db41ba 168f378f03f24f1280e76c824b3cf7fc 28941f0197eb46bfb4f8a64146b9e9d4 99f42491dddf4836b194aeb76f46c477 \
  14e3d5743f7546d5bb7f3befc72c9057 9359c41541814b968360fc4f3823892c f2779648c2444fa39a30b11b0ec1f4d3 f8c0a550cd1e441f85b46caeba6632f3 \
  b3e16399830045a7b67ec8e02447fd27 106e79855db1479fa23a4c49868e2d6d 384d36057c5b451594aa1c192af2c0e7 b0035b8713b048bb8ddf311ee67c28c8 \
  9f0343aff4814b758dc6e905aba5b5e0 53535fc3005741758c35a4b7227aaff5 6dfa32e7ec614362a29fd950b87212ca 0bf1acaa6f1d4a9bb38cfc91fd115f9c \
  b287991d98b84af1999a0d5ce1f9c5b2 4fe76fdec12d456f9b0db06b45cc53d6 68501b63b0e74068b43fd50af4da6bc3 22e9a2dafd454030b02b60a6276ba2de \
  050e8acd0bbc4da0902a8a874ef10fca 3ef4527459f5406fb4599864800ab1fa 1d942e1a2f564690a5d703fdc08657b3 09d718c9cf72401b8534d265a06a803f \
  663a0953c038434a918cb85725c88ffa 3be03b6a43aa41898c9ca806b8787052 0203f5e1bda44380914a2280e4d99689 9c23175b6f034fe292c0b5cdfddaa11a \
  3c4d505819294b4982a67218fa8baaa2 e4e3b7fdaba94868803cb4630cd3597b d7b800dfc0b44b799acdd454ac294411

etape "Polices (OFL)"
cd "$R/assets/polices"
for f in noto-sans-jp noto-serif-jp dela-gothic-one rocknroll-one reggae-one yusei-magic potta-one mochiy-pop-one zen-antique dotgothic16 train-one yuji-boku yuji-syuku shippori-mincho kaisei-decol rampart-one hachi-maru-pop; do
  [ -d "$f/package" ] || { npm pack --silent "@fontsource/$f" > /dev/null; mkdir -p "$f"; tar -xzf fontsource-"$f"-*.tgz -C "$f"; rm -f fontsource-"$f"-*.tgz; }
done
"$P" -I "$ICI/polices.py"

etape "Enseignes, affiches, ecrans, ciel"
cd "$R/ville"
"$P" "$ICI/enseignes.py" fluide affiches
"$P" "$ICI/pubs.py" boombox "$PWD/pub1.jpg" -68 9 .92,.20,.035 1,.42,.16 1000 -.17
"$P" "$ICI/pubs.py" portable_cassette_player "$PWD/pub2.jpg" -78 16 .02,.33,.42 .3,.9,1 900 .16
"$P" "$ICI/pubtexte.py"
for f in enseignes_ville ecrans_ville livrees masques prep_ciel; do "$P" "$ICI/$f.py"; done

etape "Bibliotheques de modeles"
"$P" "$ICI/prep_props.py" "$R/ville/lib_vehicules.blend" 3ef45274
for c in prep_ville:im prep_foule:foule prep_vehic:vehic prep_toits:toits prep_fond:fond prep_kobe:kobe prep_site:site rail:rail mobilier:mob; do
  "$P" "$ICI/${c%:*}.py" "$R/tokyo/lib_${c#*:}.blend"
done
for g in heros rue centre fond1 fond2; do "$P" "$ICI/prep_com.py" "$R/tokyo/lib_$g.blend" "$g"; done
