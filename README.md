# Curva Ciega: piezas para compartir / parts to share

[Español](#español) · [English](#english) · [CREDITS.md](CREDITS.md) · [LICENSE.md](LICENSE.md)

![](pictures/road.jpg)

## Español

Piezas de un juego de carros por las carreteras de Bogotá a Choachí, a Patios, por la Circunvalar y hacia Tunja, para quien haga otro. El juego entero no está aquí.

- `road/`: la carretera como datos, en JSON y GeoJSON.
- `roads/`: tres vías más como datos, hechas igual: la subida a Patios, la Circunvalar y Bogotá - Tunja.
- `models/`: 46 modelos en GLB, de autores con nombre y licencia abierta.
- `ours/`: lo que hicimos nosotros: un carro entero, el Land Cruiser 78 «La Monjita», 5 cabinas para ver desde el puesto del conductor, y las herramientas con que hicimos todo esto. Úselo como quiera, con el crédito: [LICENSE.md](LICENSE.md).
- `index.html`: una página donde se ve todo. Pide un servidor: `python3 -m http.server` en esta carpeta, y abrir `http://localhost:8000`.

### La carretera

> **Alturas**: hasta el km 15,1, del lidar de la ciudad (IDECA - UAECD, 2025, CC BY 4.0). Después, de satélite, sin revisar. En `line.json`, `height_old` es la vieja, con la que se hizo el juego.

| Archivo | Qué es | Cuántos | Licencia |
|---|---|---|---|
| [line.geojson](road/line.geojson) | La línea del eje, en dos tramos según de dónde sale la altura | 2 | ODbL 1.0 + CC BY 4.0 |
| [line.json](road/line.json) | La misma línea, un punto cada 2 m: grados, metros, altura, altura vieja, rumbo | 18658 | ODbL 1.0 + CC BY 4.0 |
| [widths.json](road/widths.json) | Ancho a cada lado de la línea amarilla, cada 20 m, del km 9 en adelante | 1849 | CC BY-SA 4.0 |
| [barriers.json](road/barriers.json) | Barandas y parapetos: estación, lado y tipo | 72 | CC BY-SA 4.0 |
| [signs.json](road/signs.json) | Señales: estación, lado y tipo | 755 | CC BY-SA 4.0 |
| [poles.json](road/poles.json) | Postes de luz y lámparas: estación, lado y tipo | 401 | CC BY-SA 4.0 |
| [houses.geojson](road/houses.geojson) | Casas y galpones: sólo la planta | 794 | ODbL 1.0 |
| [vegetation.json](road/vegetation.json) | Altura de lo que crece hasta 100 m de la vía, cada 4 m | 206345 | CC BY 4.0 |

Cada archivo dice en `fields` qué significa cada campo, y en `note` hasta dónde se puede confiar en él. Coordenadas en EPSG:4326 (grados) y EPSG:9377 (Origen Nacional, metros); en las casas, estas van en `grid`. `station` son metros por el eje desde Bogotá, y sirve para cruzar un archivo con otro: barandas, señales, postes y anchos no traen coordenadas, porque salen de fotos con otra licencia; su sitio se busca en `line.json`.

**Qué pide la ODbL**: diga en su juego «Carretera: © colaboradores de OpenStreetMap, ODbL 1.0», y si cambia o completa estos datos y los usa en público, ofrezca los datos cambiados con la misma licencia; su juego, su código y su arte no tienen que ser abiertos.

![](pictures/road-near.jpg)

![](pictures/road-heights.jpg)

### Otras vías

Tres vías más del juego, cada una en su carpeta dentro de `roads/`, hechas como `road/`: cada archivo dice en `fields` qué significa cada columna y en `note` hasta dónde se puede confiar. Cada calzada va con su línea. En Patios y en la Circunvalar las alturas van en `heights.json`, aparte de la línea: se unen con `line.json` por `station` (y `line`).

| Vía | Archivo | Qué es | Cuántos | Licencia |
|---|---|---|---|---|
| Patios | [barriers.json](roads/patios/barriers.json) | Barreras: tramo, lado, tipo, distancia a la línea y altura | 57 | CC BY-SA 4.0 |
| Patios | [houses.geojson](roads/patios/houses.geojson) | Casas del catastro de la ciudad: sólo la planta, hasta 200 m de la línea | 2454 | CC BY 4.0 |
| Patios | [heights.json](roads/patios/heights.json) | Las alturas a lo largo de la línea, cada 2 m: estación y altura, para unir con `line.json` | 3361 | CC BY-SA 4.0 |
| Patios | [line.geojson](roads/patios/line.geojson) | La misma línea, en GeoJSON, sin alturas | 1 | ODbL 1.0 + CC BY 4.0 |
| Patios | [line.json](roads/patios/line.json) | La línea amarilla de la subida, de la calle 85 hasta pasar el peaje, un punto cada 2 m; las alturas están en `heights.json` | 3361 | ODbL 1.0 + CC BY 4.0 |
| Patios | [poles.json](roads/patios/poles.json) | Postes de luz y lámparas: estación, lado y tipo | 276 | CC BY-SA 4.0 |
| Patios | [signs.json](roads/patios/signs.json) | Señales: estación, lado, tipo, para quién y cómo se ubicó | 195 | CC BY-SA 4.0 |
| Patios | [widths.json](roads/patios/widths.json) | A cada lado de la línea amarilla: la línea blanca y el borde del asfalto, cada 10 m | 673 | CC BY 4.0 |
| Circunvalar | [barriers.json](roads/circunvalar/barriers.json) | Barreras: tramo, lado, tipo, distancia a la línea y altura | 153 | CC BY-SA 4.0 |
| Circunvalar | [houses.geojson](roads/circunvalar/houses.geojson) | Casas del catastro de la ciudad: sólo la planta, hasta 200 m de la línea más cercana | 5244 | CC BY 4.0 |
| Circunvalar | [heights.json](roads/circunvalar/heights.json) | Las alturas de cada calzada, cada 2 m: calzada, estación y altura, para unir con `line.json` | 7567 | CC BY-SA 4.0 |
| Circunvalar | [line.geojson](roads/circunvalar/line.geojson) | Las mismas dos líneas, en GeoJSON, sin alturas | 2 | ODbL 1.0 + CC BY 4.0 |
| Circunvalar | [line.json](roads/circunvalar/line.json) | Las dos líneas, un punto cada 2 m: `north`, la avenida desde la vía a Choachí hasta la calle 85; `back`, la vía alta, sólo para quien va al sur; las alturas están en `heights.json` | 7567 | ODbL 1.0 + CC BY 4.0 |
| Circunvalar | [poles.json](roads/circunvalar/poles.json) | Postes de luz, lámparas y semáforos: estación, lado y tipo | 692 | CC BY-SA 4.0 |
| Circunvalar | [signs.json](roads/circunvalar/signs.json) | Señales: estación, lado, tipo, para quién y cómo se ubicó | 450 | CC BY-SA 4.0 |
| Circunvalar | [widths.json](roads/circunvalar/widths.json) | A cada lado de la línea: el borde del asfalto y los dos bordes de la mediana, cada 10 m, y cuánto más abajo va la calzada contraria | 1514 | CC BY 4.0 |
| Bogotá - Tunja | [barriers.json](roads/tunja/barriers.json) | Barreras: desde y hasta qué km, lado, tipo y altura | 56 | CC BY-SA 4.0 |
| Bogotá - Tunja | [houses.geojson](roads/tunja/houses.geojson) | Casas de Overture Maps, en su sitio original, hasta 200 m de cualquiera de las dos calzadas | 2669 | ODbL 1.0 |
| Bogotá - Tunja | [line.geojson](roads/tunja/line.geojson) | Las mismas dos calzadas, en GeoJSON | 2 | ODbL 1.0 + Copernicus DEM |
| Bogotá - Tunja | [line.json](roads/tunja/line.json) | Las dos calzadas del km 19,55 al 36,25: la línea de OpenStreetMap tal cual, un punto cada 2 m, con su km | 16655 | ODbL 1.0 + Copernicus DEM |
| Bogotá - Tunja | [poles.json](roads/tunja/poles.json) | Postes de luz y lámparas: km, lado y tipo | 562 | CC BY-SA 4.0 |
| Bogotá - Tunja | [signs.json](roads/tunja/signs.json) | Señales: km, lado y tipo | 324 | CC BY-SA 4.0 |

- **Subida a Patios** (`roads/patios/`, 6,72 km): de la calle 85 hasta pasar el peaje. La línea es la amarilla tal como está pintada, leída en las ortofotos de la ciudad de 2025; la del mapa abierto se apartaba hasta 11 m de ella. Alturas del lidar de la ciudad; donde no se creyó al lidar (una cuarta parte) se rellenaron con la altura de las cámaras de Mapillary: por eso van en `heights.json`, aparte de la línea, y ese archivo entero es CC BY-SA 4.0. Del km 6,69 al 6,72 las alturas vienen de un modelo abierto de terreno (GEDTM30): sólo sirven para un mapa. Lo que sigue hasta La Calera es un reconocimiento ligero y no está.
- **La Circunvalar** (`roads/circunvalar/`, dos líneas): `north`, la calzada de la avenida desde la vía a Choachí hasta la calle 85 (11,54 km), y `back`, la vía alta, sólo para quien va al sur (3,59 km; sus kilómetros se cuentan mirando al norte, así que quien baja los recorre al revés). La línea es el trazado propio de la ciudad para cada calzada, puesto sobre la ortofoto. Alturas del lidar de la ciudad, rellenadas como en Patios (un quinto): en `heights.json`, aparte de las líneas, CC BY-SA 4.0. Del km 6,23 al 11,54 de `north`, quien va al sur va por la otra calzada, al otro lado de la mediana: no tiene línea propia aquí, y `widths.json` dice cuánto más abajo va. Los edificios de la ciudad y la Séptima no están aquí: son de [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo).
- **Bogotá - Tunja** (`roads/tunja/`, del km 19,55 al 36,25, dos calzadas): la línea de OpenStreetMap tal cual, sin corregir sobre fotos: puede apartarse algunos metros del asfalto, sobre todo en los enlaces y en el peaje. Alturas de Copernicus DEM GLO-30, radar de satélite: la superficie con sus árboles y sus casas, sin revisar contra la vía. Señales, postes y barreras sólo por km y lado. Casas de Overture Maps en su sitio original. Ni anchos, ni carriles, ni árboles.

**Qué pide la CC BY-SA**: lo que sale de fotos de Mapillary (señales, postes, barreras, y las alturas de Patios y de la Circunvalar, que en parte se rellenaron con las cámaras: `heights.json`) es CC BY-SA 4.0. Si lo cambia y lo usa en público, comparta lo cambiado con la misma licencia y diga «Mapillary contributors, CC BY-SA 4.0».

**Qué pide Copernicus**: si usa las alturas de Tunja, diga «produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved».

### Cargar un modelo en three.js

```js
import * as THREE from 'three'
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js'
const renderer=new THREE.WebGLRenderer({antialias:true}),scene=new THREE.Scene(),camera=new THREE.PerspectiveCamera(40,innerWidth/innerHeight,.1,100)
renderer.setSize(innerWidth,innerHeight);document.body.append(renderer.domElement)
scene.background=new THREE.Color(0xdfe4e6);scene.add(new THREE.HemisphereLight(0xffffff,0x99998c,5))
camera.position.set(4,2,6);camera.lookAt(0,.7,0)
const car=(await new GLTFLoader().loadAsync('models/cars/renault-4.glb')).scene
scene.add(car)
const wheels=car.children[0].children.filter(o=>o.name.startsWith('wheel'))
renderer.setAnimationLoop(()=>{car.rotation.y+=.01;for(const w of wheels)w.rotateX(w.name.endsWith('left')?-.05:.05);renderer.render(scene,camera)})
```

Metros, y hacia arriba, el frente mirando a +z, el suelo en 0. En los carros cada acabado es un material con nombre (`paint` es la pintura) y cada rueda una pieza que gira en su x (las de la izquierda, al revés: están volteadas). En los animales, patas, cola y cabeza son piezas. La gente tiene 23 huesos. En las cabinas el timón es una pieza aparte (`steering wheel`) que gira en su z; van en el mismo origen que su carro.

### Los modelos

### Carros

| | | Archivo | De quién |
|---|---|---|---|
| <img src="pictures/renault-4.jpg" width="150" alt=""> | Renault 4 GTL | [renault-4.glb](models/cars/renault-4.glb)<br>[renault-4-light.glb](models/cars/renault-4-light.glb) | [Renault 4 GTL](https://sketchfab.com/3d-models/renault-4-gtl-871e25e8eca141a9a33d51f26453b19a), maxipub, CC BY 4.0 |
| <img src="pictures/renault-9.jpg" width="150" alt=""> | Renault 9 Broadway | [renault-9.glb](models/cars/renault-9.glb) | [Renault Broadway](https://sketchfab.com/3d-models/renault-broadway-6cb18fbc481742328e71a59ed5303e62), ardmation, CC BY 4.0 |
| <img src="pictures/chevrolet-monza.jpg" width="150" alt=""> | Chevrolet Monza SL/E | [chevrolet-monza.glb](models/cars/chevrolet-monza.glb)<br>[chevrolet-monza-light.glb](models/cars/chevrolet-monza-light.glb) | [Monza SLE 2.0](https://sketchfab.com/3d-models/monza-sle-20-77d99ee2ecaf46738f79a747f6a68d04), lael.eugenio, CC BY 4.0 |
| <img src="pictures/buseta.jpg" width="150" alt=""> | Buseta | [buseta.glb](models/cars/buseta.glb) | [Colombian Public Transport Transmilenio SITP Bus](https://sketchfab.com/3d-models/colombian-public-transport-transmilenio-sitp-bus-99af515f3e2d4af39e9c558549b98fb3), MatClark740, CC BY 4.0 |
| <img src="pictures/mercedes-sprinter.jpg" width="150" alt=""> | Mercedes Sprinter | [mercedes-sprinter.glb](models/cars/mercedes-sprinter.glb) | [Mercedes Sprinter Passenger](https://sketchfab.com/3d-models/mercedes-sprinter-passenger-d3029b62317c4956bd0a28140ffef83d), kuwalol93, CC BY 4.0 |
| <img src="pictures/renault-logan.jpg" width="150" alt=""> | Renault Logan | [renault-logan.glb](models/cars/renault-logan.glb) | [Renault Logan 2004](https://sketchfab.com/3d-models/renault-logan-2004-e4f9463f6e004b90bb977d12f6375b9c), goooddenis, CC BY 4.0 |
| <img src="pictures/renault-duster.jpg" width="150" alt=""> | Renault Duster | [renault-duster.glb](models/cars/renault-duster.glb) | [2011 Dacia (Renault) Duster](https://sketchfab.com/3d-models/2011-dacia-renault-duster-30bc2e09de66426bb67be72c95fa2476), razor24, CC BY 4.0 |
| <img src="pictures/volkswagen-escarabajo.jpg" width="150" alt=""> | Volkswagen Escarabajo | [volkswagen-escarabajo.glb](models/cars/volkswagen-escarabajo.glb)<br>[volkswagen-escarabajo-light.glb](models/cars/volkswagen-escarabajo-light.glb) | [Fusca](https://sketchfab.com/3d-models/fusca-0bf5a09fd6124ec4beb39830839b2c63), joaomoyses, CC BY 4.0 |
| <img src="pictures/bmw-330i.jpg" width="150" alt=""> | BMW 330i | [bmw-330i.glb](models/cars/bmw-330i.glb) | [BMW E46 MSport](https://sketchfab.com/3d-models/614c2f1660474178a1d4717b7492d1c7), ngon_3d (Ricy), CC BY 4.0 |
| <img src="pictures/mini-cooper-s.jpg" width="150" alt=""> | Mini Cooper S | [mini-cooper-s.glb](models/cars/mini-cooper-s.glb) | [Mini Cooper S](https://sketchfab.com/3d-models/b262744901a04cda823f17289d1a4847), cenobyte, CC BY 4.0 |
| <img src="pictures/hyundai-tucson.jpg" width="150" alt=""> | Hyundai Tucson | [hyundai-tucson.glb](models/cars/hyundai-tucson.glb) | [2015 Hyundai Tucson](https://sketchfab.com/3d-models/7674a3bd168a451daf73fc0a33d39589), razor24, CC BY 4.0 |
| <img src="pictures/fiat-147.jpg" width="150" alt=""> | Fiat 147 | [fiat-147.glb](models/cars/fiat-147.glb) | [Fiat_147](https://sketchfab.com/3d-models/6c643d284d144dcb8db46ab11285ec0b), Lael Eugenio, CC BY 4.0 |
| <img src="pictures/volkswagen-golf.jpg" width="150" alt=""> | Volkswagen Golf GTI | [volkswagen-golf.glb](models/cars/volkswagen-golf.glb) | [Volkswagen Golf II](https://sketchfab.com/3d-models/volkswagen-golf-ii-740500f10bc94e7a91c2290e445fcb39), ardmation, CC BY 4.0 |
| <img src="pictures/audi-a3.jpg" width="150" alt=""> | Audi A3 | [audi-a3.glb](models/cars/audi-a3.glb)<br>[audi-a3-light.glb](models/cars/audi-a3-light.glb) | [Audi A3 2021 trim](https://sketchfab.com/3d-models/audi-a3-2021-trim-bb52322182cb47848a6b6ffd7b03bf87), WillisChiejina, CC BY 4.0 |
| <img src="pictures/subaru-impreza.jpg" width="150" alt=""> | Subaru Impreza STI | [subaru-impreza.glb](models/cars/subaru-impreza.glb) | [2006 Subaru Impreza WRX STI](https://sketchfab.com/3d-models/d2a7a11fec074476a797fec81ac4b0e8), iammoney45, CC BY 4.0 |
| <img src="pictures/cadillac-62.jpg" width="150" alt=""> | Cadillac Series 62 | [cadillac-62.glb](models/cars/cadillac-62.glb) | [Cadillac series 62 1960](https://sketchfab.com/3d-models/cadillac-series-62-1960-b77c787b85d14cb5aa91095ba27eea7f), JalenJacobson, CC BY 4.0 |
| <img src="pictures/mercedes-g500.jpg" width="150" alt=""> | Mercedes-Benz G 500 | [mercedes-g500.glb](models/cars/mercedes-g500.glb) | [Mercedes Benz G-class W263](https://sketchfab.com/3d-models/mercedes-benz-g-class-w263-1a2a52b16cad4e618af347461817895c), Lexyc16, CC BY 4.0 |
| <img src="pictures/volvo-ex30.jpg" width="150" alt=""> | Volvo EX30 | [volvo-ex30.glb](models/cars/volvo-ex30.glb) | [Volvo EX30 - Free Low poly](https://sketchfab.com/3d-models/volvo-ex30-free-low-poly-5e87758ab84646629ada4f7516f70b95), LagzDesign, CC BY 4.0 |
| <img src="pictures/formula.jpg" width="150" alt=""> | Fórmula | [formula.glb](models/cars/formula.glb)<br>[formula-light.glb](models/cars/formula-light.glb) | [( FREE ) Formula One LP-830 SDC](https://sketchfab.com/3d-models/free-formula-one-lp-830-sdc-aeebdfa53e294e0390f3c2e8bbfe31b6), Lambo_SC04, CC BY 4.0 |
| <img src="pictures/mazda-323.jpg" width="150" alt=""> | Mazda 323 | [mazda-323.glb](models/cars/mazda-323.glb)<br>[mazda-323-light.glb](models/cars/mazda-323-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/renault-twingo.jpg" width="150" alt=""> | Renault Twingo | [renault-twingo.glb](models/cars/renault-twingo.glb)<br>[renault-twingo-light.glb](models/cars/renault-twingo-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-sprint.jpg" width="150" alt=""> | Chevrolet Sprint | [chevrolet-sprint.glb](models/cars/chevrolet-sprint.glb)<br>[chevrolet-sprint-light.glb](models/cars/chevrolet-sprint-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/lada-niva.jpg" width="150" alt=""> | Lada Niva | [lada-niva.glb](models/cars/lada-niva.glb) | [Lada Niva](https://sketchfab.com/3d-models/lada-niva-26ebf5872bce4ff4ad2baee41882d6b2), mckechniegreg6, CC BY 4.0 |
| <img src="pictures/renault-18.jpg" width="150" alt=""> | Renault 18 | [renault-18.glb](models/cars/renault-18.glb)<br>[renault-18-light.glb](models/cars/renault-18-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-swift.jpg" width="150" alt=""> | Chevrolet Swift | [chevrolet-swift.glb](models/cars/chevrolet-swift.glb)<br>[chevrolet-swift-light.glb](models/cars/chevrolet-swift-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-corsa-active.jpg" width="150" alt=""> | Chevrolet Corsa Active | [chevrolet-corsa-active.glb](models/cars/chevrolet-corsa-active.glb)<br>[chevrolet-corsa-active-light.glb](models/cars/chevrolet-corsa-active-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/subaru-leone.jpg" width="150" alt=""> | Subaru Leone | [subaru-leone.glb](models/cars/subaru-leone.glb)<br>[subaru-leone-light.glb](models/cars/subaru-leone-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-captiva.jpg" width="150" alt=""> | Chevrolet Captiva | [chevrolet-captiva.glb](models/cars/chevrolet-captiva.glb)<br>[chevrolet-captiva-light.glb](models/cars/chevrolet-captiva-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), after szymonpasterczyk, CC BY 4.0 |
| <img src="pictures/buseta-clasica.jpg" width="150" alt=""> | Buseta clásica de Bogotá | [buseta-clasica.glb](models/cars/buseta-clasica.glb)<br>[buseta-clasica-light.glb](models/cars/buseta-clasica-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |

### Cosas

| | | Archivo | De quién |
|---|---|---|---|
| <img src="pictures/road-bike.jpg" width="150" alt=""> | Bicicleta de ruta | [road-bike.glb](models/things/road-bike.glb) | [Road Bike](https://sketchfab.com/3d-models/road-bike-cb03b0657fbc4693b59194124ba713db), tanity, CC BY 4.0 |
| <img src="pictures/motorcycle-akt.jpg" width="150" alt=""> | Moto AKT TT DS 200 | [motorcycle-akt.glb](models/things/motorcycle-akt.glb) | [AKT TT DS 200](https://sketchfab.com/3d-models/e9c1ff9a40494ea59c2263fd3d6ea477), EmanuelRestrepoVelez, CC BY 4.0 |
| <img src="pictures/motorcycle-pulsar.jpg" width="150" alt=""> | Moto Pulsar 135 LS | [motorcycle-pulsar.glb](models/things/motorcycle-pulsar.glb) | [Pulsar 135 LS](https://sketchfab.com/3d-models/accbf2048c9344718791588b70d2ebf8), EmanuelRestrepoVelez, CC BY 4.0 |
| <img src="pictures/rider.jpg" width="150" alt=""> | Motociclista: cuerpo liso con 16 huesos | [rider.glb](models/things/rider.glb) | [Low Poly Male Base - Slender](https://sketchfab.com/3d-models/9a6fd72aa31540f2a6a8e8d236778a2f), mesh-base, CC BY 4.0 |
| <img src="pictures/rock-1.jpg" width="150" alt=""> | Bloque de arenisca 1 | [rock-1.glb](models/things/rock-1.glb)<br>[rock-1-light.glb](models/things/rock-1-light.glb) | [Rock Face 01](https://polyhaven.com/a/rock_face_01), Dario Barresi (Poly Haven), CC0 1.0 |
| <img src="pictures/rock-2.jpg" width="150" alt=""> | Bloque de arenisca 2 | [rock-2.glb](models/things/rock-2.glb)<br>[rock-2-light.glb](models/things/rock-2-light.glb) | [Rock Face 02](https://polyhaven.com/a/rock_face_02), Dario Barresi (Poly Haven), CC0 1.0 |

### Gente

| | | Archivo | De quién |
|---|---|---|---|
| <img src="pictures/campesino.jpg" width="150" alt=""> | Campesino con ruana | [campesino.glb](models/people/campesino.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/senora.jpg" width="150" alt=""> | Señora con bolsa | [senora.glb](models/people/senora.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/muchacho.jpg" width="150" alt=""> | Muchacho | [muchacho.glb](models/people/muchacho.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/paletero.jpg" width="150" alt=""> | Paletero de obra | [paletero.glb](models/people/paletero.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/policia.jpg" width="150" alt=""> | Policía de tránsito, sin insignias | [policia.glb](models/people/policia.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/conductor.jpg" width="150" alt=""> | Conductor | [conductor.glb](models/people/conductor.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/vendedora.jpg" width="150" alt=""> | Vendedora | [vendedora.glb](models/people/vendedora.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/ciclista.jpg" width="150" alt=""> | Ciclista | [ciclista.glb](models/people/ciclista.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/ciclista-mujer.jpg" width="150" alt=""> | Ciclista (mujer) | [ciclista-mujer.glb](models/people/ciclista-mujer.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/mensajero.jpg" width="150" alt=""> | Mensajero en moto | [mensajero.glb](models/people/mensajero.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/finquero.jpg" width="150" alt=""> | Finquero | [finquero.glb](models/people/finquero.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |

### Nuestro carro

| | | Archivo | De quién |
|---|---|---|---|
| <img src="pictures/land-cruiser-78.jpg" width="150" alt=""> | Land Cruiser 78, «La Monjita» | [land-cruiser-78.glb](ours/cars/land-cruiser-78.glb)<br>[land-cruiser-78-light.glb](ours/cars/land-cruiser-78-light.glb) | Nuestro, [CC BY 4.0](LICENSE.md) |

Hecho entero por código, con medidas publicadas. 5,20 m con el repuesto; 89.691 triángulos, y 37.416 la versión liviana. Los vidrios son transparentes y se ve la cabina por dentro; el labrado de las llantas es una textura. Sin insignias, y con las placas en blanco.

### Nuestras cabinas

| | | Archivo | De quién |
|---|---|---|---|
| <img src="pictures/renault-4-cabin.jpg" width="150" alt=""> | Cabina para el Renault 4 | [renault-4-cabin.glb](ours/cabins/renault-4-cabin.glb) | Nuestro, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/beetle-cabin.jpg" width="150" alt=""> | Cabina para el Escarabajo | [beetle-cabin.glb](ours/cabins/beetle-cabin.glb) | Nuestro, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/formula-cabin.jpg" width="150" alt=""> | Cabina para el Fórmula | [formula-cabin.glb](ours/cabins/formula-cabin.glb) | Nuestro, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/sprinter-cabin.jpg" width="150" alt=""> | Cabina para la Mercedes Sprinter | [sprinter-cabin.glb](ours/cabins/sprinter-cabin.glb) | Nuestro, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/npr-cabin.jpg" width="150" alt=""> | Cabina para la Isuzu NPR | [npr-cabin.glb](ours/cabins/npr-cabin.glb) | Nuestro, [CC BY 4.0](LICENSE.md) |

### Marcas de fabricantes

Los nombres de los carros sólo dicen qué carro es. No tenemos relación con ningún fabricante. A estos les quitamos las insignias:

- Renault 4 GTL: la placa en forma de rombo de la parrilla.
- Renault 9 Broadway: el rombo de la parrilla.
- Chevrolet Monza SL/E: el corbatín de las copas.
- Renault Logan: el rombo, adelante y atrás; adelante, su sitio quedó cerrado con pintura.
- Renault Duster: el escudo con el nombre de la marca, adelante y atrás; adelante, su sitio quedó cerrado con pintura.
- Hyundai Tucson: la H inclinada, adelante y atrás.
- Audi A3: los cuatro aros, adelante y atrás, y «A3» en la cola; la parrilla sigue donde estaban.
- Cadillac Series 62: la V cromada, adelante y atrás.
- Lada Niva: el rombo de la parrilla y la insignia del portón trasero.
- Los ocho carros y la buseta clásica de El Circunvalódromo: insignias y nombres quitados, y placas en blanco. «Flota Ruana», en la buseta, es un nombre inventado.

En estos queda una forma lisa, sin nada escrito:

- BMW 330i: dos escudos redondos sin nada, y la parrilla de riñones.
- Fiat 147: un rombo en las copas.
- Volkswagen Golf GTI: una placa redonda lisa en la parrilla.
- Mercedes-Benz G 500: una placa redonda lisa en la parrilla.

---

## English

Parts of a driving game on the roads from Bogotá to Choachí, to Patios, along the Circunvalar and towards Tunja, for whoever makes another one. The whole game is not here.

- `road/`: the road as data, in JSON and GeoJSON.
- `roads/`: three more roads as data, made the same way: the climb to Patios, the Circunvalar and Bogotá - Tunja.
- `models/`: 46 models in GLB, by named authors, under open licences.
- `ours/`: what we made: a whole car, the Land Cruiser 78 "La Monjita", 5 cabins to be seen from the driver's seat, and the tools all this was made with. Use them as you like, with credit: [LICENSE.md](LICENSE.md).
- `index.html`: a page that shows everything. It needs a server: `python3 -m http.server` in this folder, then open `http://localhost:8000`.

### The road

> **Heights**: as far as km 15.1, from the city's lidar (IDECA - UAECD, 2025, CC BY 4.0). After it, from satellite, not checked. In `line.json`, `height_old` is the older one, which the game was made with.

| File | What it is | How many | Licence |
|---|---|---|---|
| [line.geojson](road/line.geojson) | The centre line, in two stretches by where the height comes from | 2 | ODbL 1.0 + CC BY 4.0 |
| [line.json](road/line.json) | The same line, a point every 2 m: degrees, metres, height, older height, heading | 18658 | ODbL 1.0 + CC BY 4.0 |
| [widths.json](road/widths.json) | Width on each side of the yellow line, every 20 m, from km 9 on | 1849 | CC BY-SA 4.0 |
| [barriers.json](road/barriers.json) | Guardrails and parapets: station, side and kind | 72 | CC BY-SA 4.0 |
| [signs.json](road/signs.json) | Signs: station, side and kind | 755 | CC BY-SA 4.0 |
| [poles.json](road/poles.json) | Power poles and street lights: station, side and kind | 401 | CC BY-SA 4.0 |
| [houses.geojson](road/houses.geojson) | Houses and sheds: only the footprint | 794 | ODbL 1.0 |
| [vegetation.json](road/vegetation.json) | Height of what grows up to 100 m from the road, every 4 m | 206345 | CC BY 4.0 |

Each file says in `fields` what every field means, and in `note` how far it can be trusted. Coordinates in EPSG:4326 (degrees) and EPSG:9377 (Colombia's Origen Nacional, metres); in the houses the second are in `grid`. `station` is metres along the centre line from Bogotá, and joins one file to another: barriers, signs, poles and widths carry no coordinates, because they come from photos under another licence; their place is looked up in `line.json`.

**What the ODbL asks**: say in your game "Road: © OpenStreetMap contributors, ODbL 1.0", and if you change or add to these data and use them in public, offer the changed data under the same licence; your game, its code and its art do not have to be open.

### Other roads

Three more roads of the game, each in its folder under `roads/`, made like `road/`: each file says in `fields` what every column means and in `note` how far it can be trusted. Each carriageway has its own line. On the climb to Patios and on the Circunvalar the heights are in `heights.json`, apart from the line: join it to `line.json` by `station` (and `line`).

| Road | File | What it is | How many | Licence |
|---|---|---|---|---|
| Patios | [barriers.json](roads/patios/barriers.json) | Barriers: stretch, side, kind, distance from the line and height | 57 | CC BY-SA 4.0 |
| Patios | [houses.geojson](roads/patios/houses.geojson) | Houses of the city's cadastre: only the footprint, up to 200 m from the line | 2454 | CC BY 4.0 |
| Patios | [heights.json](roads/patios/heights.json) | The heights along the line, every 2 m: station and height, to join to `line.json` | 3361 | CC BY-SA 4.0 |
| Patios | [line.geojson](roads/patios/line.geojson) | The same line, as GeoJSON, without its heights | 1 | ODbL 1.0 + CC BY 4.0 |
| Patios | [line.json](roads/patios/line.json) | The yellow line of the climb, from Calle 85 to past the toll, a point every 2 m; the heights are in `heights.json` | 3361 | ODbL 1.0 + CC BY 4.0 |
| Patios | [poles.json](roads/patios/poles.json) | Power poles and street lights: station, side and kind | 276 | CC BY-SA 4.0 |
| Patios | [signs.json](roads/patios/signs.json) | Signs: station, side, kind, who reads it and how it was placed | 195 | CC BY-SA 4.0 |
| Patios | [widths.json](roads/patios/widths.json) | On each side of the yellow line: the white line and the edge of the asphalt, every 10 m | 673 | CC BY 4.0 |
| Circunvalar | [barriers.json](roads/circunvalar/barriers.json) | Barriers: stretch, side, kind, distance from the line and height | 153 | CC BY-SA 4.0 |
| Circunvalar | [houses.geojson](roads/circunvalar/houses.geojson) | Houses of the city's cadastre: only the footprint, up to 200 m from the nearer line | 5244 | CC BY 4.0 |
| Circunvalar | [heights.json](roads/circunvalar/heights.json) | The heights of each carriageway, every 2 m: line, station and height, to join to `line.json` | 7567 | CC BY-SA 4.0 |
| Circunvalar | [line.geojson](roads/circunvalar/line.geojson) | The same two lines, as GeoJSON, without their heights | 2 | ODbL 1.0 + CC BY 4.0 |
| Circunvalar | [line.json](roads/circunvalar/line.json) | The two lines, a point every 2 m: `north`, the avenue from the road to Choachí to Calle 85; `back`, the upper road, only for those going south; the heights are in `heights.json` | 7567 | ODbL 1.0 + CC BY 4.0 |
| Circunvalar | [poles.json](roads/circunvalar/poles.json) | Power poles, street lights and traffic lights: station, side and kind | 692 | CC BY-SA 4.0 |
| Circunvalar | [signs.json](roads/circunvalar/signs.json) | Signs: station, side, kind, who reads it and how it was placed | 450 | CC BY-SA 4.0 |
| Circunvalar | [widths.json](roads/circunvalar/widths.json) | On each side of the line: the edge of the asphalt and both sides of the median, every 10 m, and how much lower the other carriageway lies | 1514 | CC BY 4.0 |
| Bogotá - Tunja | [barriers.json](roads/tunja/barriers.json) | Barriers: from and to which km, side, kind and height | 56 | CC BY-SA 4.0 |
| Bogotá - Tunja | [houses.geojson](roads/tunja/houses.geojson) | Houses of Overture Maps, in their original place, up to 200 m from either carriageway | 2669 | ODbL 1.0 |
| Bogotá - Tunja | [line.geojson](roads/tunja/line.geojson) | The same two carriageways, as GeoJSON | 2 | ODbL 1.0 + Copernicus DEM |
| Bogotá - Tunja | [line.json](roads/tunja/line.json) | The two carriageways from km 19.55 to 36.25: the line of OpenStreetMap as it is, a point every 2 m, with its km | 16655 | ODbL 1.0 + Copernicus DEM |
| Bogotá - Tunja | [poles.json](roads/tunja/poles.json) | Power poles and street lights: km, side and kind | 562 | CC BY-SA 4.0 |
| Bogotá - Tunja | [signs.json](roads/tunja/signs.json) | Signs: km, side and kind | 324 | CC BY-SA 4.0 |

- **The climb to Patios** (`roads/patios/`, 6.72 km): from Calle 85 to past the toll. The line is the yellow one as it is painted, read on the orthophotos of the city of 2025; the open map's own line was up to 11 m off it. Heights from the city's lidar; where the lidar was not believed (a quarter) they were filled with the altitude of Mapillary's cameras: so they are in `heights.json`, apart from the line, and that whole file is CC BY-SA 4.0. From km 6.69 to 6.72 the heights come from an open terrain model (GEDTM30): good only for a map. What follows to La Calera is a light survey and is not here.
- **The Circunvalar** (`roads/circunvalar/`, two lines): `north`, the carriageway of the avenue from the road to Choachí to Calle 85 (11.54 km), and `back`, the upper road, only for those going south (3.59 km; its kilometres are counted looking north, so whoever goes down runs them backwards). The line is the city's own outline of each carriageway, laid on the orthophoto. Heights from the city's lidar, filled as on the climb to Patios (a fifth): in `heights.json`, apart from the lines, CC BY-SA 4.0. From km 6.23 to 11.54 of `north` those going south drive the other carriageway, beyond the median: it has no line of its own here, and `widths.json` says how much lower it lies. The city's buildings and the Séptima are not here: they are in [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo).
- **Bogotá - Tunja** (`roads/tunja/`, km 19.55 to 36.25, two carriageways): the line of OpenStreetMap as it is, not corrected on photos: it may lie some metres off the asphalt, most at the links and at the toll. Heights from Copernicus DEM GLO-30, satellite radar: the surface with its trees and houses, not checked against the road. Signs, poles and barriers by km and side only. Houses of Overture Maps in their original place. No widths, no lanes, no trees.

**What the CC BY-SA asks**: what comes from Mapillary's photos (signs, poles, barriers, and the heights of Patios and of the Circunvalar, which in part were filled with the cameras: `heights.json`) is CC BY-SA 4.0. If you change it and use it in public, share what you changed under the same licence and say "Mapillary contributors, CC BY-SA 4.0".

**What Copernicus asks**: if you use the heights of the road to Tunja, say "produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved".

### Loading a model in three.js

The ten lines are [above](#cargar-un-modelo-en-threejs). Metres, y up, the front looking at +z, the ground at 0. In the cars each finish is a material with a name (`paint` is the paint) and each wheel a part that turns about its own x (the left ones the other way: they are turned round). In the animals, legs, tail and head are parts. The people have 23 bones. In the cabins the steering wheel is a part of its own (`steering wheel`) that turns about its z; they share the origin of their car.

### The models

### Cars

| | | File | Whose |
|---|---|---|---|
| <img src="pictures/renault-4.jpg" width="150" alt=""> | Renault 4 GTL | [renault-4.glb](models/cars/renault-4.glb)<br>[renault-4-light.glb](models/cars/renault-4-light.glb) | [Renault 4 GTL](https://sketchfab.com/3d-models/renault-4-gtl-871e25e8eca141a9a33d51f26453b19a), maxipub, CC BY 4.0 |
| <img src="pictures/renault-9.jpg" width="150" alt=""> | Renault 9 Broadway | [renault-9.glb](models/cars/renault-9.glb) | [Renault Broadway](https://sketchfab.com/3d-models/renault-broadway-6cb18fbc481742328e71a59ed5303e62), ardmation, CC BY 4.0 |
| <img src="pictures/chevrolet-monza.jpg" width="150" alt=""> | Chevrolet Monza SL/E | [chevrolet-monza.glb](models/cars/chevrolet-monza.glb)<br>[chevrolet-monza-light.glb](models/cars/chevrolet-monza-light.glb) | [Monza SLE 2.0](https://sketchfab.com/3d-models/monza-sle-20-77d99ee2ecaf46738f79a747f6a68d04), lael.eugenio, CC BY 4.0 |
| <img src="pictures/buseta.jpg" width="150" alt=""> | Buseta | [buseta.glb](models/cars/buseta.glb) | [Colombian Public Transport Transmilenio SITP Bus](https://sketchfab.com/3d-models/colombian-public-transport-transmilenio-sitp-bus-99af515f3e2d4af39e9c558549b98fb3), MatClark740, CC BY 4.0 |
| <img src="pictures/mercedes-sprinter.jpg" width="150" alt=""> | Mercedes Sprinter | [mercedes-sprinter.glb](models/cars/mercedes-sprinter.glb) | [Mercedes Sprinter Passenger](https://sketchfab.com/3d-models/mercedes-sprinter-passenger-d3029b62317c4956bd0a28140ffef83d), kuwalol93, CC BY 4.0 |
| <img src="pictures/renault-logan.jpg" width="150" alt=""> | Renault Logan | [renault-logan.glb](models/cars/renault-logan.glb) | [Renault Logan 2004](https://sketchfab.com/3d-models/renault-logan-2004-e4f9463f6e004b90bb977d12f6375b9c), goooddenis, CC BY 4.0 |
| <img src="pictures/renault-duster.jpg" width="150" alt=""> | Renault Duster | [renault-duster.glb](models/cars/renault-duster.glb) | [2011 Dacia (Renault) Duster](https://sketchfab.com/3d-models/2011-dacia-renault-duster-30bc2e09de66426bb67be72c95fa2476), razor24, CC BY 4.0 |
| <img src="pictures/volkswagen-escarabajo.jpg" width="150" alt=""> | Volkswagen Escarabajo | [volkswagen-escarabajo.glb](models/cars/volkswagen-escarabajo.glb)<br>[volkswagen-escarabajo-light.glb](models/cars/volkswagen-escarabajo-light.glb) | [Fusca](https://sketchfab.com/3d-models/fusca-0bf5a09fd6124ec4beb39830839b2c63), joaomoyses, CC BY 4.0 |
| <img src="pictures/bmw-330i.jpg" width="150" alt=""> | BMW 330i | [bmw-330i.glb](models/cars/bmw-330i.glb) | [BMW E46 MSport](https://sketchfab.com/3d-models/614c2f1660474178a1d4717b7492d1c7), ngon_3d (Ricy), CC BY 4.0 |
| <img src="pictures/mini-cooper-s.jpg" width="150" alt=""> | Mini Cooper S | [mini-cooper-s.glb](models/cars/mini-cooper-s.glb) | [Mini Cooper S](https://sketchfab.com/3d-models/b262744901a04cda823f17289d1a4847), cenobyte, CC BY 4.0 |
| <img src="pictures/hyundai-tucson.jpg" width="150" alt=""> | Hyundai Tucson | [hyundai-tucson.glb](models/cars/hyundai-tucson.glb) | [2015 Hyundai Tucson](https://sketchfab.com/3d-models/7674a3bd168a451daf73fc0a33d39589), razor24, CC BY 4.0 |
| <img src="pictures/fiat-147.jpg" width="150" alt=""> | Fiat 147 | [fiat-147.glb](models/cars/fiat-147.glb) | [Fiat_147](https://sketchfab.com/3d-models/6c643d284d144dcb8db46ab11285ec0b), Lael Eugenio, CC BY 4.0 |
| <img src="pictures/volkswagen-golf.jpg" width="150" alt=""> | Volkswagen Golf GTI | [volkswagen-golf.glb](models/cars/volkswagen-golf.glb) | [Volkswagen Golf II](https://sketchfab.com/3d-models/volkswagen-golf-ii-740500f10bc94e7a91c2290e445fcb39), ardmation, CC BY 4.0 |
| <img src="pictures/audi-a3.jpg" width="150" alt=""> | Audi A3 | [audi-a3.glb](models/cars/audi-a3.glb)<br>[audi-a3-light.glb](models/cars/audi-a3-light.glb) | [Audi A3 2021 trim](https://sketchfab.com/3d-models/audi-a3-2021-trim-bb52322182cb47848a6b6ffd7b03bf87), WillisChiejina, CC BY 4.0 |
| <img src="pictures/subaru-impreza.jpg" width="150" alt=""> | Subaru Impreza STI | [subaru-impreza.glb](models/cars/subaru-impreza.glb) | [2006 Subaru Impreza WRX STI](https://sketchfab.com/3d-models/d2a7a11fec074476a797fec81ac4b0e8), iammoney45, CC BY 4.0 |
| <img src="pictures/cadillac-62.jpg" width="150" alt=""> | Cadillac Series 62 | [cadillac-62.glb](models/cars/cadillac-62.glb) | [Cadillac series 62 1960](https://sketchfab.com/3d-models/cadillac-series-62-1960-b77c787b85d14cb5aa91095ba27eea7f), JalenJacobson, CC BY 4.0 |
| <img src="pictures/mercedes-g500.jpg" width="150" alt=""> | Mercedes-Benz G 500 | [mercedes-g500.glb](models/cars/mercedes-g500.glb) | [Mercedes Benz G-class W263](https://sketchfab.com/3d-models/mercedes-benz-g-class-w263-1a2a52b16cad4e618af347461817895c), Lexyc16, CC BY 4.0 |
| <img src="pictures/volvo-ex30.jpg" width="150" alt=""> | Volvo EX30 | [volvo-ex30.glb](models/cars/volvo-ex30.glb) | [Volvo EX30 - Free Low poly](https://sketchfab.com/3d-models/volvo-ex30-free-low-poly-5e87758ab84646629ada4f7516f70b95), LagzDesign, CC BY 4.0 |
| <img src="pictures/formula.jpg" width="150" alt=""> | Fórmula | [formula.glb](models/cars/formula.glb)<br>[formula-light.glb](models/cars/formula-light.glb) | [( FREE ) Formula One LP-830 SDC](https://sketchfab.com/3d-models/free-formula-one-lp-830-sdc-aeebdfa53e294e0390f3c2e8bbfe31b6), Lambo_SC04, CC BY 4.0 |
| <img src="pictures/mazda-323.jpg" width="150" alt=""> | Mazda 323 | [mazda-323.glb](models/cars/mazda-323.glb)<br>[mazda-323-light.glb](models/cars/mazda-323-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/renault-twingo.jpg" width="150" alt=""> | Renault Twingo | [renault-twingo.glb](models/cars/renault-twingo.glb)<br>[renault-twingo-light.glb](models/cars/renault-twingo-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-sprint.jpg" width="150" alt=""> | Chevrolet Sprint | [chevrolet-sprint.glb](models/cars/chevrolet-sprint.glb)<br>[chevrolet-sprint-light.glb](models/cars/chevrolet-sprint-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/lada-niva.jpg" width="150" alt=""> | Lada Niva | [lada-niva.glb](models/cars/lada-niva.glb) | [Lada Niva](https://sketchfab.com/3d-models/lada-niva-26ebf5872bce4ff4ad2baee41882d6b2), mckechniegreg6, CC BY 4.0 |
| <img src="pictures/renault-18.jpg" width="150" alt=""> | Renault 18 | [renault-18.glb](models/cars/renault-18.glb)<br>[renault-18-light.glb](models/cars/renault-18-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-swift.jpg" width="150" alt=""> | Chevrolet Swift | [chevrolet-swift.glb](models/cars/chevrolet-swift.glb)<br>[chevrolet-swift-light.glb](models/cars/chevrolet-swift-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-corsa-active.jpg" width="150" alt=""> | Chevrolet Corsa Active | [chevrolet-corsa-active.glb](models/cars/chevrolet-corsa-active.glb)<br>[chevrolet-corsa-active-light.glb](models/cars/chevrolet-corsa-active-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/subaru-leone.jpg" width="150" alt=""> | Subaru Leone | [subaru-leone.glb](models/cars/subaru-leone.glb)<br>[subaru-leone-light.glb](models/cars/subaru-leone-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |
| <img src="pictures/chevrolet-captiva.jpg" width="150" alt=""> | Chevrolet Captiva | [chevrolet-captiva.glb](models/cars/chevrolet-captiva.glb)<br>[chevrolet-captiva-light.glb](models/cars/chevrolet-captiva-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), after szymonpasterczyk, CC BY 4.0 |
| <img src="pictures/buseta-clasica.jpg" width="150" alt=""> | Classic buseta of Bogotá | [buseta-clasica.glb](models/cars/buseta-clasica.glb)<br>[buseta-clasica-light.glb](models/cars/buseta-clasica-light.glb) | [El Circunvalódromo](https://github.com/drmalito93/el-circunvalodromo), Dr Malito (@isJuanma), CC BY 4.0 |

### Things

| | | File | Whose |
|---|---|---|---|
| <img src="pictures/road-bike.jpg" width="150" alt=""> | Road bike | [road-bike.glb](models/things/road-bike.glb) | [Road Bike](https://sketchfab.com/3d-models/road-bike-cb03b0657fbc4693b59194124ba713db), tanity, CC BY 4.0 |
| <img src="pictures/motorcycle-akt.jpg" width="150" alt=""> | Motorcycle AKT TT DS 200 | [motorcycle-akt.glb](models/things/motorcycle-akt.glb) | [AKT TT DS 200](https://sketchfab.com/3d-models/e9c1ff9a40494ea59c2263fd3d6ea477), EmanuelRestrepoVelez, CC BY 4.0 |
| <img src="pictures/motorcycle-pulsar.jpg" width="150" alt=""> | Motorcycle Pulsar 135 LS | [motorcycle-pulsar.glb](models/things/motorcycle-pulsar.glb) | [Pulsar 135 LS](https://sketchfab.com/3d-models/accbf2048c9344718791588b70d2ebf8), EmanuelRestrepoVelez, CC BY 4.0 |
| <img src="pictures/rider.jpg" width="150" alt=""> | Rider: plain body with 16 bones | [rider.glb](models/things/rider.glb) | [Low Poly Male Base - Slender](https://sketchfab.com/3d-models/9a6fd72aa31540f2a6a8e8d236778a2f), mesh-base, CC BY 4.0 |
| <img src="pictures/rock-1.jpg" width="150" alt=""> | Sandstone block 1 | [rock-1.glb](models/things/rock-1.glb)<br>[rock-1-light.glb](models/things/rock-1-light.glb) | [Rock Face 01](https://polyhaven.com/a/rock_face_01), Dario Barresi (Poly Haven), CC0 1.0 |
| <img src="pictures/rock-2.jpg" width="150" alt=""> | Sandstone block 2 | [rock-2.glb](models/things/rock-2.glb)<br>[rock-2-light.glb](models/things/rock-2-light.glb) | [Rock Face 02](https://polyhaven.com/a/rock_face_02), Dario Barresi (Poly Haven), CC0 1.0 |

### People

| | | File | Whose |
|---|---|---|---|
| <img src="pictures/campesino.jpg" width="150" alt=""> | Farmer in a ruana | [campesino.glb](models/people/campesino.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/senora.jpg" width="150" alt=""> | Woman with a shopping bag | [senora.glb](models/people/senora.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/muchacho.jpg" width="150" alt=""> | Young man | [muchacho.glb](models/people/muchacho.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/paletero.jpg" width="150" alt=""> | Road worker | [paletero.glb](models/people/paletero.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/policia.jpg" width="150" alt=""> | Traffic officer, no badges | [policia.glb](models/people/policia.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/conductor.jpg" width="150" alt=""> | Driver | [conductor.glb](models/people/conductor.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/vendedora.jpg" width="150" alt=""> | Street seller | [vendedora.glb](models/people/vendedora.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/ciclista.jpg" width="150" alt=""> | Cyclist | [ciclista.glb](models/people/ciclista.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/ciclista-mujer.jpg" width="150" alt=""> | Cyclist (woman) | [ciclista-mujer.glb](models/people/ciclista-mujer.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/mensajero.jpg" width="150" alt=""> | Motorcycle courier | [mensajero.glb](models/people/mensajero.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |
| <img src="pictures/finquero.jpg" width="150" alt=""> | Smallholder | [finquero.glb](models/people/finquero.glb) | [MakeHuman system assets, MPFB 2](https://github.com/makehumancommunity/mpfb2), MakeHuman community (Data Collection AB, Joel Palmius, Jonas Hauquier), CC0 1.0 |

### Our car

| | | File | Whose |
|---|---|---|---|
| <img src="pictures/land-cruiser-78.jpg" width="150" alt=""> | Land Cruiser 78, "La Monjita" | [land-cruiser-78.glb](ours/cars/land-cruiser-78.glb)<br>[land-cruiser-78-light.glb](ours/cars/land-cruiser-78-light.glb) | Ours, [CC BY 4.0](LICENSE.md) |

Made entirely by code, from published measurements. 5.20 m with its spare wheel; 89,691 triangles, and 37,416 in the light version. The windows are clear and the cabin shows through them; the tread of the tyres is a texture. No badges, and blank number plates.

### Our cabins

| | | File | Whose |
|---|---|---|---|
| <img src="pictures/renault-4-cabin.jpg" width="150" alt=""> | Cabin for the Renault 4 | [renault-4-cabin.glb](ours/cabins/renault-4-cabin.glb) | Ours, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/beetle-cabin.jpg" width="150" alt=""> | Cabin for the Beetle | [beetle-cabin.glb](ours/cabins/beetle-cabin.glb) | Ours, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/formula-cabin.jpg" width="150" alt=""> | Cabin for the single-seater | [formula-cabin.glb](ours/cabins/formula-cabin.glb) | Ours, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/sprinter-cabin.jpg" width="150" alt=""> | Cabin for the Mercedes Sprinter | [sprinter-cabin.glb](ours/cabins/sprinter-cabin.glb) | Ours, [CC BY 4.0](LICENSE.md) |
| <img src="pictures/npr-cabin.jpg" width="150" alt=""> | Cabin for the Isuzu NPR | [npr-cabin.glb](ours/cabins/npr-cabin.glb) | Ours, [CC BY 4.0](LICENSE.md) |

### Makers' marks

The names of the cars only say which car each one is. We have no link with any maker. We took the badges off these:

- Renault 4 GTL: the lozenge plate on the grille.
- Renault 9 Broadway: the lozenge on the grille.
- Chevrolet Monza SL/E: the bow tie on the wheel caps.
- Renault Logan: the lozenge, front and back; its seat in front closed with paint.
- Renault Duster: the shield with the maker's name, front and back; its seat in front closed with paint.
- Hyundai Tucson: the slanted H, front and back.
- Audi A3: the four rings, front and back, and "A3" on the tail; the grille goes on where they were.
- Cadillac Series 62: the chrome V, front and back.
- Lada Niva: the lozenge on the grille, and the badge on the tailgate.
- The eight cars and the classic buseta of El Circunvalódromo: badges and names taken off, number plates blank. "Flota Ruana", on the buseta, is an invented name.

These keep a plain shape with nothing on it:

- BMW 330i: two round badges with nothing on them, and the kidney grille.
- Fiat 147: a lozenge on the wheel caps.
- Volkswagen Golf GTI: a plain round plate on the grille.
- Mercedes-Benz G 500: a plain round plate on the grille.
