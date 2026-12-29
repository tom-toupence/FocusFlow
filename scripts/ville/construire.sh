#!/usr/bin/env bash
# Reconstruit la scene Blender de la landing : telechargements, bibliotheques, enseignes, puis scene.blend
# Usage : bash scripts/ville/construire.sh   (dossier de travail : VILLE_TRAVAIL, par defaut ~/ville-travail)
set -euo pipefail
ICI="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export VILLE_TRAVAIL="${VILLE_TRAVAIL:-$HOME/ville-travail}" PYTHONHASHSEED=0
R="$VILLE_TRAVAIL"; P="$R/venv/bin/python"; mkdir -p "$R/assets/polices" "$R/ville/ens"
etape() { echo "== $*"; }

etape "Blender en module Python"
[ -x "$P" ] || uv venv --python 3.13 "$R/venv"
uv pip install -q --python "$P" bpy==5.3.1 pillow scipy fonttools brotli OpenEXR

etape "Poly Haven (CC0)"
cd "$R/assets"
PIECES="comfy_cafe phone_shop decor_shop billiard_hall warm_restaurant_night warm_bar fireplace hotel_room wooden_lounge gym_entrance en_suite cinema_lobby surgery anniversary_lounge colorful_studio christmas_photo_studio_04"
python3 "$ICI/telecharger_polyhaven.py" 4k modern_buildings_night asphalt_02 worn_asphalt concrete_pavers concrete_tiles_02
python3 "$ICI/telecharger_polyhaven.py" 2k concrete_wall_008 green_metal_rust rusty_painted_metal factory_brick painted_metal_shutter \
  plastic_crate_01 plastic_crate_02 standing_chalkboard_01 exterior_aircon_unit industrial_wall_lamp water_manhole_cover boombox portable_cassette_player $PIECES

etape "Sketchfab (CC-BY 4.0)"
python3 "$ICI/telecharger_sketchfab.py" source 528a732e84c44fd49c4726f341014a23
python3 "$ICI/telecharger_sketchfab.py" gltf 52b73f6ea18a440cb42734840d5edc72 d96380fb001345cca9a9be121f3e43d5 2305f0fe03ba44229a1f768dcb48bd8f \
  348da01c195d46eca29e478e98aab16c 3ef4527459f5406fb4599864800ab1fa 138a753d04dd4d8f8982d8f5583d212d 4768555100004c75b5167d1aa02c683b \
  7602bef4b19742ddabb68a1231414ce1 61f49ec9b1d941319a78bc8dda8fa53d f3dc37ced5d548ef98c7ee8bd2ad5491 5bc2755daf934419a176604163ffbd20 \
  da6507928c0c4a5c8776008cdb9f747e cd71038373d5427099a7970f1a1af2df a46bc9f67aaa415bb4f3241eef900e7f acf520f450d14dd799f98a6fede3edf5 c659bd0accab47c6bbe390cf822a2b92

etape "Polices (OFL)"
cd "$R/assets/polices"
for f in noto-sans-jp noto-serif-jp dela-gothic-one rocknroll-one reggae-one yusei-magic potta-one mochiy-pop-one zen-antique dotgothic16 train-one yuji-boku yuji-syuku shippori-mincho kaisei-decol rampart-one hachi-maru-pop; do
  [ -d "$f/package" ] || { npm pack --silent "@fontsource/$f" > /dev/null; mkdir -p "$f"; tar -xzf fontsource-"$f"-*.tgz -C "$f"; rm -f fontsource-"$f"-*.tgz; }
done
"$P" -I "$ICI/polices.py"

etape "Bibliotheques de modeles"
cd "$R/ville"
"$P" "$ICI/prep_props.py" "$PWD/lib_vehicules.blend" 3ef45274 138a753d
"$P" "$ICI/prep_props.py" "$PWD/lib_rue.blend" 47685551 7602bef4 5bc2755d f3dc37ce 61f49ec9
"$P" "$ICI/prep_props.py" "$PWD/lib_velo.blend" da650792
"$P" "$ICI/prep_tours.py" "$PWD/lib_tours.blend" 52b73f6e:t_londres:1 d96380fb:t_atlanta:1 2305f0fe:t_singapour:1
"$P" "$ICI/prep_gens.py" "$PWD/lib_gens1.blend" a46bc9f6:eric1:marche a46bc9f6:eric2:debout acf520f4:carla1:marche2
"$P" "$ICI/prep_gens.py" "$PWD/lib_gens2.blend" c659bd0a:claudia1:marche c659bd0a:claudia2:debout acf520f4:carla2:marche
"$P" "$ICI/prep_gens.py" "$PWD/lib_gens3.blend" cd710383:homme1:marche cd710383:homme2:debout cd710383:homme3:marche2
"$P" "$ICI/prep_int.py"

etape "Interieurs et enseignes"
"$P" "$ICI/vues_int.py" tout "${PIECES// /,}"
"$P" -I "$ICI/atlas_int.py"
"$P" -I "$ICI/enseignes.py" izakaya verticales horizontales ecrans divers nebuleuse
"$P" -I "$ICI/marquage.py"
"$P" -I "$ICI/tissus.py"
"$P" -I "$ICI/ens_angle.py"
"$P" "$ICI/pubs.py" boombox "$PWD/pub1.jpg" -68 9 .92,.20,.035 1,.42,.16 1000 -.17
"$P" "$ICI/pubs.py" portable_cassette_player "$PWD/pub2.jpg" -78 16 .02,.33,.42 .3,.9,1 900 .16
"$P" -I "$ICI/pubtexte.py"

etape "Immeubles aux fenetres eclairees"
"$P" "$ICI/hkgen.py" "$PWD/lib_hk1.blend" "hk1:etages=7,long=4,larg=3,linge=0,ens=0,sol=0,graine=3" "hk2:etages=9,long=3,larg=3,linge=0,ens=0,sol=0,graine=11" "hk3:etages=5,long=5,larg=3,linge=0,ens=0,sol=0,graine=21"
"$P" "$ICI/hkgen.py" "$PWD/lib_hk2.blend" "hk4:etages=8,long=4,larg=4,linge=0,ens=0,sol=0,graine=31" "hk5:etages=6,long=3,larg=3,linge=0,ens=0,sol=0,graine=44" "hk6:etages=11,long=4,larg=3,linge=0,ens=0,sol=0,graine=57"
"$P" "$ICI/prep_hk.py"

etape "Scene"
"$P" "$ICI/scene.py" "$PWD/scene.blend" | grep objets
