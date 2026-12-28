# Curva Ciega: piezas para compartir / parts to share

[Español](#español) · [English](#english) · [CREDITS.md](CREDITS.md) · [LICENSE.md](LICENSE.md)

![](pictures/road.jpg)

## Español

Piezas de un juego de carros por la carretera de Bogotá a Choachí, para quien haga otro. El juego entero no está aquí.

- `road/`: la carretera como datos, en JSON y GeoJSON.
- `models/`: 36 modelos en GLB, de autores con nombre y licencia abierta.
- `ours/`: lo que hicimos nosotros: 5 cabinas para ver desde el puesto del conductor, y las herramientas con que hicimos todo esto. Úselo como quiera, con el crédito: [LICENSE.md](LICENSE.md).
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

En estos queda una forma lisa, sin nada escrito:

- BMW 330i: dos escudos redondos sin nada, y la parrilla de riñones.
- Fiat 147: un rombo en las copas.
- Volkswagen Golf GTI: una placa redonda lisa en la parrilla.
- Mercedes-Benz G 500: una placa redonda lisa en la parrilla.

---

## English

Parts of a driving game on the road from Bogotá to Choachí, for whoever makes another one. The whole game is not here.

- `road/`: the road as data, in JSON and GeoJSON.
- `models/`: 36 models in GLB, by named authors, under open licences.
- `ours/`: what we made: 5 cabins to be seen from the driver's seat, and the tools all this was made with. Use them as you like, with credit: [LICENSE.md](LICENSE.md).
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

These keep a plain shape with nothing on it:

- BMW 330i: two round badges with nothing on them, and the kidney grille.
- Fiat 147: a lozenge on the wheel caps.
- Volkswagen Golf GTI: a plain round plate on the grille.
- Mercedes-Benz G 500: a plain round plate on the grille.
