# Credits

One line for each file of this folder: author, source, licence, changes. A file without a line here is a mistake: `tools/share/check.mjs`, in the game's repository, stops at it.
The full texts are in `LICENSES/`. The models carry their author and licence inside too (`asset.copyright`).

The heights of the road as far as km 15.1: «Modelo Digital de Terreno de la ciudad de Bogotá, año 2025», Secretaría Distrital de Planeación, IDECA - UAECD, CC BY 4.0. Changes: read every 10 m along the road.
The heights after it, and the older ones, were produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.
The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30.

## Every file

### The road

- `road/line.geojson`: Bogotá - Choachí, centre line. © OpenStreetMap contributors, ODbL 1.0; Modelo Digital de Terreno de la ciudad de Bogotá, año 2025, Secretaría Distrital de Planeación, IDECA - UAECD, CC BY 4.0; produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Licence: ODbL 1.0; the heights as far as km 15.1: CC BY 4.0. Changes: ways joined, smoothed and drawn every 2 m; heights read from the lidar every 10 m, and past it from Copernicus, smoothed.
- `road/line.json`: Bogotá - Choachí, centre line, every 2 m. © OpenStreetMap contributors, ODbL 1.0; Modelo Digital de Terreno de la ciudad de Bogotá, año 2025, Secretaría Distrital de Planeación, IDECA - UAECD, CC BY 4.0; produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Licence: ODbL 1.0; the heights as far as km 15.1: CC BY 4.0. Changes: ways joined, smoothed and drawn every 2 m; heights read from the lidar every 10 m, and past it from Copernicus, smoothed; the older ones all from Copernicus.
- `road/widths.json`: Bogotá - Choachí, width between the painted lines, every 20 m. Mapillary contributors (juanmelo, MiguelForero and others), CC BY-SA 4.0. Licence: CC BY-SA 4.0. Changes: measured on the photos.
- `road/barriers.json`: Bogotá - Choachí, barriers. Mapillary contributors (juanmelo, MiguelForero and others), CC BY-SA 4.0; produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved. Licence: CC BY-SA 4.0. Changes: read off the photos and the fall of the land.
- `road/signs.json`: Bogotá - Choachí, road signs. Mapillary contributors (juanmelo, MiguelForero and others), CC BY-SA 4.0. Licence: CC BY-SA 4.0. Changes: detections joined, each given its station.
- `road/poles.json`: Bogotá - Choachí, power poles and street lights. Mapillary contributors (juanmelo, MiguelForero and others), CC BY-SA 4.0. Licence: CC BY-SA 4.0. Changes: detections joined, gaps filled.
- `road/houses.geojson`: Bogotá - Choachí, buildings beside the road. Overture Maps Foundation, buildings 2026-12-16: © OpenStreetMap contributors, Microsoft, Google Open Buildings, Esri Community Maps, ODbL 1.0. Licence: ODbL 1.0. Changes: each footprint made a rectangle.
- `road/vegetation.json`: Bogotá - Choachí, height of what grows up to 100 m from the road. Meta and World Resources Institute, CHMv2 global 1 m canopy height map (Brandt et al. 2026, doi:10.5281/zenodo.20628959), CC BY 4.0. Licence: CC BY 4.0. Changes: read every 4 m along the road.

### Other roads

The heights of the climb to Patios and of the Circunvalar are in `heights.json`, apart from their lines: the lidar of the city of 2025, «Modelo Digital de Terreno de la ciudad de Bogotá. Año 2025», Secretaría Distrital de Planeación, IDECA - UAECD, CC BY 4.0, and where the lidar was not believed (a quarter of the climb, a fifth of the avenue) the altitudes of camera runs, Mapillary contributors, CC BY-SA 4.0; so each of those two files is CC BY-SA 4.0, and no line file carries a height. Those of the road to Tunja were produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

- `roads/patios/barriers.json`: Bogotá - Patios, barriers. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos and detections). Licence: CC BY-SA 4.0. Changes: read from the game's pieces; touching rows of one kind, side and height joined.
- `roads/patios/houses.geojson`: Bogotá - Patios, buildings beside the road. «Construcción. Bogotá D.C.», UAECD, Datos Abiertos Bogotá / IDECA, CC BY 4.0. Licence: CC BY 4.0. Changes: the rectangles the game made of the cadastre, those within 200 m of the line.
- `roads/patios/heights.json`: Bogotá - Patios, the heights along the yellow line, every 2 m. «Modelo Digital de Terreno de la ciudad de Bogotá. Año 2025», Secretaría Distrital de Planeación, IDECA - UAECD, Datos Abiertos Bogotá, CC BY 4.0; GEDTM30, global ensemble digital terrain model, OpenGeoHub, CC BY 4.0: the heights past km 6.69, mixed with the altitudes of the camera runs; altitudes of camera runs, Mapillary contributors, CC BY-SA 4.0: they helped to fill the heights where the lidar was not believed; only the filled height is here, no photo. Licence: CC BY-SA 4.0. Changes: the heights that line.json held, read every 2 m from the game's pieces: from the lidar, and past km 6.69 from GEDTM30, filled where the lidar was not believed; one row for each row of line.json, by station; nothing added.
- `roads/patios/line.geojson`: Bogotá - Patios, yellow line. © OpenStreetMap contributors, ODbL 1.0; orthophotos of the city and the Cerros Orientales, 2025, Secretaría Distrital de Planeación, IDECA - UAECD, Bogotá: looked at and measured, no picture kept, CC BY 4.0. Licence: ODbL 1.0; the line as measured on the orthophotos: CC BY 4.0. Changes: the same line as GeoJSON, without its heights: they are in heights.json.
- `roads/patios/line.json`: Bogotá - Patios, the climb from Calle 85 past the toll, yellow line, every 2 m. © OpenStreetMap contributors, ODbL 1.0; orthophotos of the city and the Cerros Orientales, 2025, Secretaría Distrital de Planeación, IDECA - UAECD, Bogotá: looked at and measured, no picture kept, CC BY 4.0. Licence: ODbL 1.0; the line as measured on the orthophotos: CC BY 4.0. Changes: the line as the game holds it in the pieces of this climb, read every 2 m and put in degrees and on the grid of EPSG:9377; its heights taken out to heights.json; nothing added.
- `roads/patios/poles.json`: Bogotá - Patios, power poles and street lights. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos and detections). Licence: CC BY-SA 4.0. Changes: read from the game's pieces; station and side worked out from the place each has there.
- `roads/patios/signs.json`: Bogotá - Patios, road signs. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos and detections). Licence: CC BY-SA 4.0. Changes: read from the game's pieces; plates with words on them left out.
- `roads/patios/widths.json`: Bogotá - Patios, metres from the yellow line to the white lines and to the edge of the asphalt, every 10 m. orthophotos of the city and the Cerros Orientales, 2025, IDECA - UAECD, Bogotá: looked at and measured, no picture kept, CC BY 4.0. Licence: CC BY 4.0. Changes: read every 10 m from the game's pieces; the white lines of the first 490 m left out: there they were the dashes between the lanes.
- `roads/circunvalar/barriers.json`: Bogotá - the Circunvalar, barriers. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos and detections). Licence: CC BY-SA 4.0. Changes: read from the game's pieces; touching rows of one kind, side and height joined.
- `roads/circunvalar/houses.geojson`: Bogotá - the Circunvalar, buildings beside the avenue. «Construcción. Bogotá D.C.», UAECD, Datos Abiertos Bogotá / IDECA, CC BY 4.0. Licence: CC BY 4.0. Changes: the rectangles the game made of the cadastre, those within 200 m of the lines.
- `roads/circunvalar/heights.json`: Bogotá - the Circunvalar, the heights along the line of each carriageway, every 2 m. «Modelo Digital de Terreno de la ciudad de Bogotá. Año 2025», Secretaría Distrital de Planeación, IDECA - UAECD, Datos Abiertos Bogotá, CC BY 4.0; altitudes of camera runs, Mapillary contributors, CC BY-SA 4.0: they helped to fill the heights where the lidar was not believed; only the filled height is here, no photo. Licence: CC BY-SA 4.0. Changes: the heights that line.json held, read every 2 m from the game's pieces, each carriageway by itself, filled where the lidar was not believed; one row for each row of line.json, by line and station; nothing added.
- `roads/circunvalar/line.geojson`: Bogotá - the Circunvalar, the line of each carriageway. © OpenStreetMap contributors, ODbL 1.0; «Calzada», «Separador», «Andén», «Puente. Bogotá D.C.», Instituto de Desarrollo Urbano, Datos Abiertos Bogotá, CC BY 4.0; orthophotos of the city and the Cerros Orientales, 2025, Secretaría Distrital de Planeación, IDECA - UAECD, Bogotá: looked at and measured, no picture kept, CC BY 4.0. Licence: ODbL 1.0; the line as measured on the city's carriageways and the orthophotos: CC BY 4.0. Changes: the same lines as GeoJSON, without their heights: they are in heights.json.
- `roads/circunvalar/line.json`: Bogotá - the Circunvalar, the line of each carriageway, every 2 m. © OpenStreetMap contributors, ODbL 1.0; «Calzada», «Separador», «Andén», «Puente. Bogotá D.C.», Instituto de Desarrollo Urbano, Datos Abiertos Bogotá, CC BY 4.0; orthophotos of the city and the Cerros Orientales, 2025, Secretaría Distrital de Planeación, IDECA - UAECD, Bogotá: looked at and measured, no picture kept, CC BY 4.0. Licence: ODbL 1.0; the line as measured on the city's carriageways and the orthophotos: CC BY 4.0. Changes: the two lines as the game holds them in its pieces, read every 2 m and put in degrees and on the grid of EPSG:9377; their heights taken out to heights.json; nothing added.
- `roads/circunvalar/poles.json`: Bogotá - the Circunvalar, power poles, street lights and traffic lights. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos and detections). Licence: CC BY-SA 4.0. Changes: read from the game's pieces; station and side worked out from the place each has there; bus stops not taken.
- `roads/circunvalar/signs.json`: Bogotá - the Circunvalar, road signs. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos and detections). Licence: CC BY-SA 4.0. Changes: read from the game's pieces; plates with words on them left out.
- `roads/circunvalar/widths.json`: Bogotá - the Circunvalar, metres from the line to the edge of the asphalt and to both sides of the median, every 10 m. «Calzada», «Separador», «Andén», «Puente. Bogotá D.C.», Instituto de Desarrollo Urbano, Datos Abiertos Bogotá, CC BY 4.0; orthophotos of the city and the Cerros Orientales, 2025, IDECA - UAECD, Bogotá: looked at and measured, no picture kept, CC BY 4.0. Licence: CC BY 4.0. Changes: read every 10 m from the game's pieces.
- `roads/tunja/barriers.json`: Bogotá - Tunja, barriers by km and side. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos). Licence: CC BY-SA 4.0. Changes: read from the game's files; only the km, the side and the kind.
- `roads/tunja/houses.geojson`: Bogotá - Tunja, buildings beside the road. Overture Maps Foundation, buildings 2026-12-16.0: © OpenStreetMap contributors, Microsoft, Esri Community Maps, Google Open Buildings, ODbL 1.0. Licence: ODbL 1.0. Changes: the footprints as they are; those under 20 square metres and further than 200 m from both carriageways left out.
- `roads/tunja/line.geojson`: Bogotá - Tunja, both carriageways. © OpenStreetMap contributors, ODbL 1.0; Copernicus DEM GLO-30, © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved; The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30. Licence: ODbL 1.0; the heights: Copernicus DEM GLO-30. Changes: the same lines as GeoJSON.
- `roads/tunja/line.json`: Bogotá - Tunja, both carriageways, every 2 m. © OpenStreetMap contributors, ODbL 1.0; Copernicus DEM GLO-30, © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018, provided under COPERNICUS by the European Union and ESA; all rights reserved; The organisations in charge of the Copernicus programme by law or by delegation do not incur any liability for any use of the Copernicus WorldDEM-30. Licence: ODbL 1.0; the heights: Copernicus DEM GLO-30. Changes: the ways of OpenStreetMap as they are, every 2 m, only from km 19.55 to 36.25; heights read from Copernicus DEM GLO-30; nothing corrected.
- `roads/tunja/poles.json`: Bogotá - Tunja, poles and street lights by km and side. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos). Licence: CC BY-SA 4.0. Changes: read from the game's files; only the km, the side and the kind.
- `roads/tunja/signs.json`: Bogotá - Tunja, road signs by km and side. Mapillary contributors, CC BY-SA 4.0 (derived data: worked out from photos). Licence: CC BY-SA 4.0. Changes: read from the game's files; only the km, the side and the kind.

### Models by others

- `models/cars/renault-4.glb`: "Renault 4 GTL" by [maxipub](https://sketchfab.com/maxipub), https://sketchfab.com/3d-models/renault-4-gtl-871e25e8eca141a9a33d51f26453b19a. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles (gltf-transform); scaled to 3.66 m; wheels made parts of their own; badges removed.
- `models/cars/renault-4-light.glb`: "Renault 4 GTL" by [maxipub](https://sketchfab.com/maxipub), https://sketchfab.com/3d-models/renault-4-gtl-871e25e8eca141a9a33d51f26453b19a. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles (gltf-transform); scaled to 3.66 m; wheels made parts of their own; badges removed; the light version.
- `models/cars/renault-9.glb`: "Renault Broadway" by [ardmation](https://sketchfab.com/ardmation), https://sketchfab.com/3d-models/renault-broadway-6cb18fbc481742328e71a59ed5303e62. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; one of the two cars in the file; scaled to 4.06 m; wheels made parts of their own; badges removed.
- `models/cars/chevrolet-monza.glb`: "Monza SLE 2.0" by [lael.eugenio](https://sketchfab.com/lael.eugenio), https://sketchfab.com/3d-models/monza-sle-20-77d99ee2ecaf46738f79a747f6a68d04. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles; scaled to 4.37 m; wheels made parts of their own; badges removed.
- `models/cars/chevrolet-monza-light.glb`: "Monza SLE 2.0" by [lael.eugenio](https://sketchfab.com/lael.eugenio), https://sketchfab.com/3d-models/monza-sle-20-77d99ee2ecaf46738f79a747f6a68d04. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles; scaled to 4.37 m; wheels made parts of their own; badges removed; the light version.
- `models/cars/buseta.glb`: "Colombian Public Transport Transmilenio SITP Bus" by [MatClark740](https://sketchfab.com/MatClark740), https://sketchfab.com/3d-models/colombian-public-transport-transmilenio-sitp-bus-99af515f3e2d4af39e9c558549b98fb3. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 8.6 m; wheels made parts of their own.
- `models/cars/mercedes-sprinter.glb`: "Mercedes Sprinter Passenger" by [kuwalol93](https://sketchfab.com/kuwalol93), https://sketchfab.com/3d-models/mercedes-sprinter-passenger-d3029b62317c4956bd0a28140ffef83d. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 5.93 m; wheels made parts of their own.
- `models/cars/renault-logan.glb`: "Renault Logan 2004" by [goooddenis](https://sketchfab.com/goooddenis), https://sketchfab.com/3d-models/renault-logan-2004-e4f9463f6e004b90bb977d12f6375b9c. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 4.29 m; wheels made parts of their own; badges removed.
- `models/cars/renault-duster.glb`: "2011 Dacia (Renault) Duster" by [razor24](https://sketchfab.com/razor24), https://sketchfab.com/3d-models/2011-dacia-renault-duster-30bc2e09de66426bb67be72c95fa2476. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 4.315 m; wheels made parts of their own; badges removed.
- `models/cars/volkswagen-escarabajo.glb`: "Fusca" by [joaomoyses](https://sketchfab.com/joaomoyses), https://sketchfab.com/3d-models/fusca-0bf5a09fd6124ec4beb39830839b2c63. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles; scaled to 4.07 m; wheels made parts of their own.
- `models/cars/volkswagen-escarabajo-light.glb`: "Fusca" by [joaomoyses](https://sketchfab.com/joaomoyses), https://sketchfab.com/3d-models/fusca-0bf5a09fd6124ec4beb39830839b2c63. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles; scaled to 4.07 m; wheels made parts of their own; the light version.
- `models/cars/bmw-330i.glb`: "BMW E46 MSport" by [ngon_3d (Ricy)](https://sketchfab.com/ngon_3d), https://sketchfab.com/3d-models/614c2f1660474178a1d4717b7492d1c7. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 4.471 m; wheels made parts of their own.
- `models/cars/mini-cooper-s.glb`: "Mini Cooper S" by [cenobyte](https://sketchfab.com/cenobyte), https://sketchfab.com/3d-models/b262744901a04cda823f17289d1a4847. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 3.714 m; wheels made parts of their own.
- `models/cars/hyundai-tucson.glb`: "2015 Hyundai Tucson" by [razor24](https://sketchfab.com/razor24), https://sketchfab.com/3d-models/7674a3bd168a451daf73fc0a33d39589. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 4.475 m; wheels made parts of their own; badges removed.
- `models/cars/fiat-147.glb`: "Fiat_147" by [Lael Eugenio](https://sketchfab.com/lael.eugenio), https://sketchfab.com/3d-models/6c643d284d144dcb8db46ab11285ec0b. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 3.63 m; wheels made parts of their own.
- `models/cars/volkswagen-golf.glb`: "Volkswagen Golf II" by [ardmation](https://sketchfab.com/ardmation), https://sketchfab.com/3d-models/volkswagen-golf-ii-740500f10bc94e7a91c2290e445fcb39. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 3.985 m; wheels made parts of their own.
- `models/cars/audi-a3.glb`: "Audi A3 2021 trim" by [WillisChiejina](https://sketchfab.com/WillisChiejina), https://sketchfab.com/3d-models/audi-a3-2021-trim-bb52322182cb47848a6b6ffd7b03bf87. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles, number plate left out; scaled to 4.495 m; wheels made parts of their own; badges removed.
- `models/cars/audi-a3-light.glb`: "Audi A3 2021 trim" by [WillisChiejina](https://sketchfab.com/WillisChiejina), https://sketchfab.com/3d-models/audi-a3-2021-trim-bb52322182cb47848a6b6ffd7b03bf87. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles, number plate left out; scaled to 4.495 m; wheels made parts of their own; badges removed; the light version.
- `models/cars/subaru-impreza.glb`: "2006 Subaru Impreza WRX STI" by [iammoney45](https://sketchfab.com/iammoney45), https://sketchfab.com/3d-models/d2a7a11fec074476a797fec81ac4b0e8. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; tailpipe raised; scaled to 4.465 m; wheels made parts of their own.
- `models/cars/cadillac-62.glb`: "Cadillac series 62 1960" by [JalenJacobson](https://sketchfab.com/JalenJacobson), https://sketchfab.com/3d-models/cadillac-series-62-1960-b77c787b85d14cb5aa91095ba27eea7f. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; fewer triangles; scaled to 5.715 m; wheels made parts of their own; badges removed.
- `models/cars/mercedes-g500.glb`: "Mercedes Benz G-class W263" by [Lexyc16](https://sketchfab.com/Lexyc16), https://sketchfab.com/3d-models/mercedes-benz-g-class-w263-1a2a52b16cad4e618af347461817895c. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 4.662 m; wheels made parts of their own.
- `models/cars/volvo-ex30.glb`: "Volvo EX30 - Free Low poly" by [LagzDesign](https://sketchfab.com/LagzDesign), https://sketchfab.com/3d-models/volvo-ex30-free-low-poly-5e87758ab84646629ada4f7516f70b95. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; scaled to 4.233 m; wheels made parts of their own.
- `models/cars/formula.glb`: "( FREE ) Formula One LP-830 SDC" by [Lambo_SC04](https://sketchfab.com/3Duae), https://sketchfab.com/3d-models/free-formula-one-lp-830-sdc-aeebdfa53e294e0390f3c2e8bbfe31b6. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; its textures and every sign on it left out; scaled to 5.2 m; wheels made parts of their own.
- `models/cars/formula-light.glb`: "( FREE ) Formula One LP-830 SDC" by [Lambo_SC04](https://sketchfab.com/3Duae), https://sketchfab.com/3d-models/free-formula-one-lp-830-sdc-aeebdfa53e294e0390f3c2e8bbfe31b6. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; its textures and every sign on it left out; scaled to 5.2 m; wheels made parts of their own; the light version.
- `models/cars/mazda-323.glb`: "Mazda 323" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.995 m long; wheels made parts of their own.
- `models/cars/mazda-323-light.glb`: "Mazda 323" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.995 m long; wheels made parts of their own; the light version.
- `models/cars/renault-twingo.glb`: "Renault Twingo" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.43 m long; wheels made parts of their own.
- `models/cars/renault-twingo-light.glb`: "Renault Twingo" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.43 m long; wheels made parts of their own; the light version.
- `models/cars/chevrolet-sprint.glb`: "Chevrolet Sprint" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.77 m long; wheels made parts of their own.
- `models/cars/chevrolet-sprint-light.glb`: "Chevrolet Sprint" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.77 m long; wheels made parts of their own; the light version.
- `models/cars/lada-niva.glb`: "Lada Niva" by [mckechniegreg6](https://sketchfab.com/mckechniegreg6), https://sketchfab.com/3d-models/lada-niva-26ebf5872bce4ff4ad2baee41882d6b2. CC BY 4.0. Changes: its materials turned into named finishes, without its textures; running gear and the small parts of the cabin left out; scaled to 3.72 m; wheels made parts of their own; badges removed; the light version, the only one the game has.
- `models/cars/renault-18.glb`: "Renault 18" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 4.4 m long; wheels made parts of their own.
- `models/cars/renault-18-light.glb`: "Renault 18" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 4.4 m long; wheels made parts of their own; the light version.
- `models/cars/chevrolet-swift.glb`: "Chevrolet Swift" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.65 m long; wheels made parts of their own.
- `models/cars/chevrolet-swift-light.glb`: "Chevrolet Swift" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.65 m long; wheels made parts of their own; the light version.
- `models/cars/chevrolet-corsa-active.glb`: "Chevrolet Corsa Active" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.74 m long; wheels made parts of their own.
- `models/cars/chevrolet-corsa-active-light.glb`: "Chevrolet Corsa Active" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 3.74 m long; wheels made parts of their own; the light version.
- `models/cars/subaru-leone.glb`: "Subaru Leone" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 4.28 m long; wheels made parts of their own.
- `models/cars/subaru-leone-light.glb`: "Subaru Leone" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 4.28 m long; wheels made parts of their own; the light version.
- `models/cars/chevrolet-captiva.glb`: "Chevrolet Captiva" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo, after "Opel Antara 2006-2017" by [szymonpasterczyk](https://sketchfab.com/szymonpasterczyk), https://sketchfab.com/3d-models/8c8162c11a364f95bf3adb0ee96fe5f2 (also CC BY 4.0). CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 4.58 m long; wheels made parts of their own.
- `models/cars/chevrolet-captiva-light.glb`: "Chevrolet Captiva" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo, after "Opel Antara 2006-2017" by [szymonpasterczyk](https://sketchfab.com/szymonpasterczyk), https://sketchfab.com/3d-models/8c8162c11a364f95bf3adb0ee96fe5f2 (also CC BY 4.0). CC BY 4.0. Changes: its materials turned into named finishes; badges and names taken off; blank number plates; 4.58 m long; wheels made parts of their own; the light version.
- `models/cars/buseta-clasica.glb`: "Classic buseta of Bogotá" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badge taken off; blank number plates; painted bands and an invented company name of ours; 7.02 m long; wheels made parts of their own.
- `models/cars/buseta-clasica-light.glb`: "Classic buseta of Bogotá" by [Dr Malito (@isJuanma)](https://github.com/drmalito93), https://github.com/drmalito93/el-circunvalodromo. CC BY 4.0. Changes: its materials turned into named finishes; badge taken off; blank number plates; painted bands and an invented company name of ours; 7.02 m long; wheels made parts of their own; the light version.
- `models/things/road-bike.glb`: "Road Bike" by [tanity](https://sketchfab.com/tanity), https://sketchfab.com/3d-models/road-bike-cb03b0657fbc4693b59194124ba713db. CC BY 4.0. Changes: fewer triangles, material colours at the corners; wheels and cranks are parts that turn.
- `models/things/motorcycle-akt.glb`: "AKT TT DS 200" by [EmanuelRestrepoVelez](https://sketchfab.com/EmanuelRestrepoVelez), https://sketchfab.com/3d-models/e9c1ff9a40494ea59c2263fd3d6ea477. CC BY 4.0. Changes: fewer triangles, luggage taken off, paint is a material of its own; wheels are parts that turn.
- `models/things/motorcycle-pulsar.glb`: "Pulsar 135 LS" by [EmanuelRestrepoVelez](https://sketchfab.com/EmanuelRestrepoVelez), https://sketchfab.com/3d-models/accbf2048c9344718791588b70d2ebf8. CC BY 4.0. Changes: fewer triangles, paint is a material of its own; wheels are parts that turn.
- `models/things/rider.glb`: "Low Poly Male Base - Slender" by [mesh-base](https://sketchfab.com/mesh-base), https://sketchfab.com/3d-models/9a6fd72aa31540f2a6a8e8d236778a2f. CC BY 4.0. Changes: its 72 joints merged into 16, fingers curled round a grip. No clothes: the game paints them on.
- `models/things/rock-1.glb`: "Rock Face 01" by [Dario Barresi (Poly Haven)](https://polyhaven.com), https://polyhaven.com/a/rock_face_01. CC0 1.0. Changes: fewer triangles; only its shape and its light and dark are kept, the colour is ours. A shell, open at the back: sink it into a hillside.
- `models/things/rock-1-light.glb`: "Rock Face 01" by [Dario Barresi (Poly Haven)](https://polyhaven.com), https://polyhaven.com/a/rock_face_01. CC0 1.0. Changes: fewer triangles; only its shape and its light and dark are kept, the colour is ours; the light version. A shell, open at the back: sink it into a hillside.
- `models/things/rock-2.glb`: "Rock Face 02" by [Dario Barresi (Poly Haven)](https://polyhaven.com), https://polyhaven.com/a/rock_face_02. CC0 1.0. Changes: fewer triangles; only its shape and its light and dark are kept, the colour is ours. A shell, open at the back: sink it into a hillside.
- `models/things/rock-2-light.glb`: "Rock Face 02" by [Dario Barresi (Poly Haven)](https://polyhaven.com), https://polyhaven.com/a/rock_face_02. CC0 1.0. Changes: fewer triangles; only its shape and its light and dark are kept, the colour is ours; the light version. A shell, open at the back: sink it into a hillside.
- `models/people/campesino.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones.
- `models/people/senora.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones. Dark spots in the folds of the sleeves and a hole in the back of the cardigan: the game has them too.
- `models/people/muchacho.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones. Dark spots in the folds of the sleeves: the game has them too.
- `models/people/paletero.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones. Dark spots in the folds of the sleeves: the game has them too.
- `models/people/policia.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones.
- `models/people/conductor.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones. Dark spots in the folds of the sleeves: the game has them too.
- `models/people/vendedora.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones.
- `models/people/ciclista.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones.
- `models/people/ciclista-mujer.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones.
- `models/people/mensajero.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones.
- `models/people/finquero.glb`: "MakeHuman system assets, MPFB 2" by [MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier)](http://www.makehumancommunity.org), https://github.com/makehumancommunity/mpfb2. CC0 1.0. Changes: body mixed and posed, clothes cut and draped, painted and baked by us; 23 bones.

### Pictures of them

Each picture has the licence of the model it shows, and the same author.

- `pictures/renault-4.jpg`: picture of "Renault 4 GTL" by maxipub. CC BY 4.0. Taken by us.
- `pictures/renault-9.jpg`: picture of "Renault Broadway" by ardmation. CC BY 4.0. Taken by us.
- `pictures/chevrolet-monza.jpg`: picture of "Monza SLE 2.0" by lael.eugenio. CC BY 4.0. Taken by us.
- `pictures/buseta.jpg`: picture of "Colombian Public Transport Transmilenio SITP Bus" by MatClark740. CC BY 4.0. Taken by us.
- `pictures/mercedes-sprinter.jpg`: picture of "Mercedes Sprinter Passenger" by kuwalol93. CC BY 4.0. Taken by us.
- `pictures/renault-logan.jpg`: picture of "Renault Logan 2004" by goooddenis. CC BY 4.0. Taken by us.
- `pictures/renault-duster.jpg`: picture of "2011 Dacia (Renault) Duster" by razor24. CC BY 4.0. Taken by us.
- `pictures/volkswagen-escarabajo.jpg`: picture of "Fusca" by joaomoyses. CC BY 4.0. Taken by us.
- `pictures/bmw-330i.jpg`: picture of "BMW E46 MSport" by ngon_3d (Ricy). CC BY 4.0. Taken by us.
- `pictures/mini-cooper-s.jpg`: picture of "Mini Cooper S" by cenobyte. CC BY 4.0. Taken by us.
- `pictures/hyundai-tucson.jpg`: picture of "2015 Hyundai Tucson" by razor24. CC BY 4.0. Taken by us.
- `pictures/fiat-147.jpg`: picture of "Fiat_147" by Lael Eugenio. CC BY 4.0. Taken by us.
- `pictures/volkswagen-golf.jpg`: picture of "Volkswagen Golf II" by ardmation. CC BY 4.0. Taken by us.
- `pictures/audi-a3.jpg`: picture of "Audi A3 2021 trim" by WillisChiejina. CC BY 4.0. Taken by us.
- `pictures/subaru-impreza.jpg`: picture of "2006 Subaru Impreza WRX STI" by iammoney45. CC BY 4.0. Taken by us.
- `pictures/cadillac-62.jpg`: picture of "Cadillac series 62 1960" by JalenJacobson. CC BY 4.0. Taken by us.
- `pictures/mercedes-g500.jpg`: picture of "Mercedes Benz G-class W263" by Lexyc16. CC BY 4.0. Taken by us.
- `pictures/volvo-ex30.jpg`: picture of "Volvo EX30 - Free Low poly" by LagzDesign. CC BY 4.0. Taken by us.
- `pictures/formula.jpg`: picture of "( FREE ) Formula One LP-830 SDC" by Lambo_SC04. CC BY 4.0. Taken by us.
- `pictures/road-bike.jpg`: picture of "Road Bike" by tanity. CC BY 4.0. Taken by us.
- `pictures/motorcycle-akt.jpg`: picture of "AKT TT DS 200" by EmanuelRestrepoVelez. CC BY 4.0. Taken by us.
- `pictures/motorcycle-pulsar.jpg`: picture of "Pulsar 135 LS" by EmanuelRestrepoVelez. CC BY 4.0. Taken by us.
- `pictures/rider.jpg`: picture of "Low Poly Male Base - Slender" by mesh-base. CC BY 4.0. Taken by us.
- `pictures/rock-1.jpg`: picture of "Rock Face 01" by Dario Barresi (Poly Haven). CC0 1.0. Taken by us.
- `pictures/rock-2.jpg`: picture of "Rock Face 02" by Dario Barresi (Poly Haven). CC0 1.0. Taken by us.
- `pictures/campesino.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/senora.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/muchacho.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/paletero.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/policia.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/conductor.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/vendedora.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/ciclista.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/ciclista-mujer.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/mensajero.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/finquero.jpg`: picture of "MakeHuman system assets, MPFB 2" by MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier). CC0 1.0. Taken by us.
- `pictures/road.jpg`: picture of the road, © OpenStreetMap contributors. ODbL 1.0. Drawn by the page.
- `pictures/road-near.jpg`: the same, nearer, with houses (Overture Maps). ODbL 1.0. Drawn by the page.
- `pictures/road-heights.jpg`: its heights: IDECA - UAECD, CC BY 4.0, and Copernicus DEM. Drawn by the page.
- `pictures/mazda-323.jpg`: picture of "Mazda 323" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.
- `pictures/renault-twingo.jpg`: picture of "Renault Twingo" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.
- `pictures/chevrolet-sprint.jpg`: picture of "Chevrolet Sprint" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.
- `pictures/lada-niva.jpg`: picture of "Lada Niva" by mckechniegreg6. CC BY 4.0. Taken by us.
- `pictures/renault-18.jpg`: picture of "Renault 18" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.
- `pictures/chevrolet-swift.jpg`: picture of "Chevrolet Swift" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.
- `pictures/chevrolet-corsa-active.jpg`: picture of "Chevrolet Corsa Active" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.
- `pictures/subaru-leone.jpg`: picture of "Subaru Leone" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.
- `pictures/chevrolet-captiva.jpg`: picture of "Chevrolet Captiva" by Dr Malito (@isJuanma), after "Opel Antara 2006-2017" by szymonpasterczyk. CC BY 4.0. Taken by us.
- `pictures/buseta-clasica.jpg`: picture of "Classic buseta of Bogotá" by Dr Malito (@isJuanma). CC BY 4.0. Taken by us.

### Code and texts by others

- `page/three/three.module.min.js`: three.js r180 by the three.js authors, https://threejs.org. MIT. No changes.
- `page/three/three.core.min.js`: three.js r180 by the three.js authors, https://threejs.org. MIT. No changes.
- `page/three/addons/loaders/GLTFLoader.js`: three.js r180 by the three.js authors, https://threejs.org. MIT. No changes.
- `page/three/addons/utils/BufferGeometryUtils.js`: three.js r180 by the three.js authors, https://threejs.org. MIT. No changes.
- `page/three/addons/environments/RoomEnvironment.js`: three.js r180 by the three.js authors, https://threejs.org. MIT. No changes.
- `LICENSES/ODbL-1.0.txt`: the licence itself, from Open Data Commons. CC BY 4.0, as its authors give it. No changes.
- `LICENSES/CC-BY-4.0.txt`: the licence itself, from Creative Commons. CC0 1.0. No changes.
- `LICENSES/CC-BY-SA-4.0.txt`: the licence itself, from Creative Commons. CC0 1.0. No changes.
- `LICENSES/CC0-1.0.txt`: the dedication itself, from Creative Commons. CC0 1.0. No changes.
- `LICENSES/MIT-three.js.txt`: the notice of three.js. MIT. No changes.
- `LICENSES/MIT-Curva-Ciega.txt`: the notice of our own code. MIT. No changes.
- `LICENSES/Copernicus-DEM-GLO-30.txt`: the licence itself, by the European Commission and ESA. Copernicus DEM. No changes.

### Ours

By the authors of Curva Ciega. Free to use, change and sell, with credit: [LICENSE.md](LICENSE.md). Art and texts CC BY 4.0, code MIT (LICENSES/MIT-Curva-Ciega.txt).

- `ours/cars/land-cruiser-78.glb`: Land Cruiser 78, "La Monjita", by the authors of Curva Ciega. CC BY 4.0. How: every shape made by our own script, from published measurements; photographs only looked at. Its light and dark are worked out from its own shape; the tread and lettering of the tyre are drawn by us, with the font Aileron (CC0 1.0). No badges; blank number plates.
- `ours/cars/land-cruiser-78-light.glb`: Land Cruiser 78, "La Monjita", by the authors of Curva Ciega. CC BY 4.0. How: every shape made by our own script, from published measurements; photographs only looked at. Its light and dark are worked out from its own shape; the tread and lettering of the tyre are drawn by us, with the font Aileron (CC0 1.0). No badges; blank number plates; the light version.
- `pictures/land-cruiser-78.jpg`: picture of our own model. CC BY 4.0.
- `ours/cabins/renault-4-cabin.glb`: Cabin for the Renault 4, by the authors of Curva Ciega. CC BY 4.0. How: shapes, dials and lettering made by us; its surfaces are eight scans from Poly Haven (Blue Metal Plate, Linoleum Brown, Rubber Tiles, Weathered PVC Tank, Brown Leather, Rough Linen, Leather White, Dirty Carpet), CC0 1.0. Made to be seen from the driver's seat. It fits its car at the same origin.
- `ours/cabins/beetle-cabin.glb`: Cabin for the Beetle, by the authors of Curva Ciega. CC BY 4.0. How: shapes, dials and lettering made by us; its surfaces are eight scans from Poly Haven (Blue Metal Plate, Linoleum Brown, Rubber Tiles, Weathered PVC Tank, Brown Leather, Rough Linen, Leather White, Dirty Carpet), CC0 1.0. Made to be seen from the driver's seat. It fits its car at the same origin.
- `ours/cabins/formula-cabin.glb`: Cabin for the single-seater, by the authors of Curva Ciega. CC BY 4.0. How: shapes, dials and lettering made by us; its surfaces are eight scans from Poly Haven (Blue Metal Plate, Linoleum Brown, Rubber Tiles, Weathered PVC Tank, Brown Leather, Rough Linen, Leather White, Dirty Carpet), CC0 1.0. Made to be seen from the driver's seat. It fits its car at the same origin.
- `ours/cabins/sprinter-cabin.glb`: Cabin for the Mercedes Sprinter, by the authors of Curva Ciega. CC BY 4.0. How: shapes, dials and lettering made by us; its surfaces are eight scans from Poly Haven (Blue Metal Plate, Linoleum Brown, Rubber Tiles, Weathered PVC Tank, Brown Leather, Rough Linen, Leather White, Dirty Carpet), CC0 1.0. Made to be seen from the driver's seat. It fits models/cars/mercedes-sprinter.glb at the same origin.
- `ours/cabins/npr-cabin.glb`: Cabin for the Isuzu NPR, by the authors of Curva Ciega. CC BY 4.0. How: shapes, dials and lettering made by us; its surfaces are eight scans from Poly Haven (Blue Metal Plate, Linoleum Brown, Rubber Tiles, Weathered PVC Tank, Brown Leather, Rough Linen, Leather White, Dirty Carpet), CC0 1.0. Made to be seen from the driver's seat. The lorry itself is not here.
- `pictures/renault-4-cabin.jpg`: picture of our own model. CC BY 4.0.
- `pictures/beetle-cabin.jpg`: picture of our own model. CC BY 4.0.
- `pictures/formula-cabin.jpg`: picture of our own model. CC BY 4.0.
- `pictures/sprinter-cabin.jpg`: picture of our own model. CC BY 4.0.
- `pictures/npr-cabin.jpg`: picture of our own model. CC BY 4.0.
- `ours/tools/route/build_choachi.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/route/profile.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/route/overture_buildings.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/route/buildings.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/glb_mat_to_car.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/inspect_glb.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/materials.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/layout.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/components.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/dump_textures.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/where.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/read_car.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/cabin/r4.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/cabin/beetle.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/cabin/formula.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/cabin/mesh.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/cabin/sculpt.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/cabin/transport.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/cabin/skins.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/props/build_moto.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/props/glb_to_prop.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/props/tag_wheels.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/assemble.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/blend.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/campesino.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/cast.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/cloth.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/finish.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/garments.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/hems.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/human.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/pack.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/paint.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/person.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/people/pose.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/share/car_to_glb.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/share/unbadge.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/share/things_to_glb.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/share/glb.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/share/lidar_heights.py`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/share/crs.mjs`: tool, see `ours/tools/README.md`. MIT.
- `ours/tools/car/maps/a3-willischiejina.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/bus-matclark.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/caddy62-jalenjacobson.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/duster-razor24.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/e46-ricy.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/ex30-lagzdesign.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/f147-lael.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/formula-lamboSC04.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/fusca-joaomoyses.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/gclass-lexyc16.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/golf2-ardmation.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/logan-goooddenis.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/mini-cenobyte.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/monza-lael.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/r4-maxipub.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/r9-ardmation.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/sprinter-kuwalol.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/sti-iammoney45.json`: which finish each material of that car gets. MIT.
- `ours/tools/car/maps/tucson-razor24.json`: which finish each material of that car gets. MIT.
- `pictures/share.jpg`: the cabin of the Renault 4, for the preview of links. CC BY 4.0.
- `ours/tools/README.md`: what each tool does. CC BY 4.0.
- `index.html`: the page that shows the folder. MIT.
- `page/main.js`: the page that shows the folder. MIT.
- `page/road.js`: the page that shows the folder. MIT.
- `page/roads.js`: the page that shows the folder. MIT.
- `page/scene.js`: the page that shows the folder. MIT.
- `page/style.css`: the page that shows the folder. MIT.
- `page/list.json`: names, authors and licences of the models, for the page. MIT.
- `README.md`: text. CC BY 4.0.
- `CREDITS.md`: text. CC BY 4.0.
- `LICENSE.md`: text. CC BY 4.0.
