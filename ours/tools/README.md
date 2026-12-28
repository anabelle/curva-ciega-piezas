# Tools

The ones that made what is in this folder and need no key and no file of ours. Each was tried by itself in an empty folder. They run with [uv](https://docs.astral.sh/uv/), from the folder `ours/`; what they need is written at the top of each.

**A car**, from the file its author publishes (Sketchfab, link in `CREDITS.md`) to ours:

```sh
uv run --with numpy python tools/car/materials.py golf.glb          # what it is made of
uv run --with numpy --with scipy --with pillow python tools/car/glb_mat_to_car.py golf.glb golf.car --map tools/car/maps/golf2-ardmation.json --length 3.985
uv run tools/share/car_to_glb.py golf.car golf.glb --paint '#b3101f' --credit '"Volkswagen Golf II" by ardmation, CC BY 4.0'
```

`tools/share/unbadge.py` takes the maker's badges off eight of the cars, and closes the grille where they were (`--unbadge renault-duster` in the last line, with `--with scipy` after `uv run`).

`maps/` says which finish each material gets. `inspect_glb`, `layout`, `components`, `where`, `dump_textures` (into a folder that exists) and `read_car` are for looking.

**The road**: `uv run tools/route/build_choachi.py` fetches OpenStreetMap, Copernicus and ESA WorldCover (some 360 MB) and writes the line and the land into `src/routes/`. Then `profile.py` prints its slopes, `uv run tools/share/lidar_heights.py` sets it against the city's lidar, and `overture_buildings.py` and `buildings.py` find the houses. `tools/share/crs.mjs` goes from degrees to EPSG:9377 and back.

**A cabin** (about 100,000 triangles, a minute or two): `uv run --python 3.13 tools/cabin/r4.py`, or `beetle.py`, or `formula.py`, into `public/models/`, which has to exist. Then `skins.py` (`--beetle` for the other) fetches the scans of Poly Haven and packs them.

**Bikes and animals**: `tools/props/build_moto.py` and `glb_to_prop.py` make a small mesh coloured at its corners out of a GLB; `tag_wheels.py` finds the parts that turn. `tools/share/things_to_glb.py` turns them into GLB again.

**People**: `tools/people/`. Unpack the [MakeHuman system assets](https://files.makehumancommunity.org/asset_packs/makehuman_system_assets/makehuman_system_assets_cc0.zip) into `$PEOPLE_DATA/mh` and the data of [MPFB 2](https://github.com/makehumancommunity/mpfb2) into `$PEOPLE_DATA/mpfb`, then

```sh
uv run --python 3.13 --with bpy==5.3.1 --with pillow --with scipy --with numba --with meshoptimizer --with embreex python tools/people/person.py muchacho
```

Recipes in `cast.py` and `campesino.py`; the clothes are cut and draped, so it takes a while.

**Not here**, because they need the game or a key: what reads the street photos (widths, signs, poles), what lays trees and barriers along the road, what draws the dials in the running game, the makers of the cabins of the Sprinter and the NPR, and the script that wrote the rider with 16 bones.
