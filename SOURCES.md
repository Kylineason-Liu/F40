# F40 / Nordschleife · Sources, adaptations and credits

**English** · [简体中文](SOURCES.zh-CN.md)

This independently produced 3D animation uses the vehicle and circuit names to identify the subjects on screen. The visuals, driving performance and editing were created for this project. No race broadcasts, game footage or live-action video were used as backgrounds. Rights to the brands, events and original photographs belong to their respective owners.

## Sound

- **Ferrari F40 – engine and exhaust sound** · Car Trends. The [audio on Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Ferrari_F40_-_engine_and_exhaust_sound_%28YouTube_yfF5gtwxBzY%29.opus) comes from the [original video](https://www.youtube.com/watch?v=yfF5gtwxBzY). Commons lists the recording under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/) and notes that the licence at the external source still awaits independent review. Verify the original licence before public release and keep the attribution with the film. The project sampled, edited and pitch-shifted the Ogg transcode available on Commons. The mix accounts for engine RPM, speed relative to the camera, distance and occlusion.
- **Hi Fi Brutality** · Jason Shaw, [Audionautix](https://audionautix.com/free-music/hard-rock) · [Source file](https://audionautix.com/Music/HiFiBrutality.mp3) · [Licence terms](https://audionautix.com/creative-commons-music) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Excerpts were edited and equalised, with levels adjusted for each shot.
- The project synthesised wind noise, in-cabin drivetrain sounds, gear changes, impacts over road joints and tyre noise. Motion data from the animation synchronises the sound with the picture. The mix uses no synchronous location recordings from these four corners. The original recording and music are in `assets/Audio/Sources/`. The finished video also carries credits and licence information in the container’s comment field.

## Maps, aerial imagery and terrain

**© GeoBasis-DE / LVermGeoRP 2026, dl-de/by-2-0, www.lvermgeo.rlp.de** · [Open data](https://lvermgeo.rlp.de/geodaten-geoshop/open-data) · [Datenlizenz Deutschland – Namensnennung 2.0](https://www.govdata.de/dl-de/by-2-0).

The project uses the 2025 [DGM1 digital terrain model](https://geoshop.rlp.de/opendata-dgm1.html) and [DOM1 digital surface model](https://geoshop.rlp.de/opendata-dom1.html) alongside 2023 [DOP20 orthophotos](https://geoshop.rlp.de/opendata-dop20.html) from Rhineland-Palatinate. [Survey.json](assets/Survey/Survey.json) records the original tiles, checksums, data years and local coordinate origin. The data was mosaicked, cropped, aligned and resampled to derive the terrain mesh, gradients, tree canopy, ground cover zones, road surface and roadside markings. Reconstructed geometry adds detail to nearby kerbs, concrete slabs, guardrails and the road network. The weather, individual tree shapes, spectators, vehicles and wear on the markings are artistic reconstructions.

**© [OpenStreetMap contributors](https://www.openstreetmap.org/copyright)** · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The circuit’s road network comes from a local Overpass extract, aligned to the orthophotos, smoothed and converted to local metric coordinates. Both the [original extract](assets/Survey/Map-original.json) and the [aligned route](assets/Survey/Alignment.csv) are included. The extracted and derived OSM road data are available under the ODbL. Licences for other assets are listed separately on this page.

## Lighting, ground surfaces and vegetation

The following assets come from [Poly Haven](https://polyhaven.com/license) under [CC0](https://creativecommons.org/publicdomain/zero/1.0/). The sky uses a separate daylight environment map, reoriented for the scene with direct sunlight isolated. Material channels were cropped, blended, scaled and tinted. Plant meshes were simplified and their materials rebuilt before the plants were scattered across the terrain.

| Use | Asset | Creator |
| --- | --- | --- |
| Track skylight | [Kloofendal 48d Partly Cloudy (Pure Sky)](https://polyhaven.com/a/kloofendal_48d_partly_cloudy_puresky) | Greg Zaal, Jarod Guest |
| Asphalt, joints, metal and concrete | [Asphalt Track](https://polyhaven.com/a/asphalt_track) | Dimitrios Savva |
| Asphalt, joints, metal and concrete | [Asphalt 04](https://polyhaven.com/a/asphalt_04) | Jenelle van Heerden, Sergej Majboroda |
| Asphalt, joints, metal and concrete | [Asphalt 02](https://polyhaven.com/a/asphalt_02) | Rob Tuytel |
| Asphalt, joints, metal and concrete | [Asphalt 05](https://polyhaven.com/a/asphalt_05) | Amal Kumar |
| Asphalt, joints, metal and concrete | [Asphalt 07](https://polyhaven.com/a/asphalt_07) | Charlotte Baglioni |
| Asphalt, joints, metal and concrete | [Brushed Concrete 04](https://polyhaven.com/a/brushed_concrete_04) | Amal Kumar |
| Asphalt, joints, metal and concrete | [Metal Plate](https://polyhaven.com/a/metal_plate) | Rob Tuytel |
| Roadside ground cover | [Gravel](https://polyhaven.com/a/gravel) | Dimitrios Savva |
| Roadside ground cover | [Forest Leaves 04](https://polyhaven.com/a/forest_leaves_04) | Rob Tuytel |
| Roadside ground cover | [Grass Ground](https://polyhaven.com/a/grass_ground) | Charlotte Baglioni |
| Roadside ground cover | [Grass Concrete Pavement](https://polyhaven.com/a/grass_concrete_pavement) | Charlotte Baglioni |
| Cockpit and racing suit | [Brown Leather](https://polyhaven.com/a/brown_leather) | Rob Tuytel |
| Cockpit and racing suit | [Scuba Suede](https://polyhaven.com/a/scuba_suede) | colormass, Rico Cilliers |
| Cockpit and racing suit | [Velour Velvet](https://polyhaven.com/a/velour_velvet) | colormass, Rico Cilliers |
| Cockpit and racing suit | [Denim Fabric 03](https://polyhaven.com/a/denim_fabric_03) | colormass, Rico Cilliers |
| Cockpit and racing suit | [Denim Fabric 05](https://polyhaven.com/a/denim_fabric_05) | colormass, Rico Cilliers |
| Woodland | [Tree Small 02](https://polyhaven.com/a/tree_small_02) | Rico Cilliers |
| Woodland | [Shrub 01](https://polyhaven.com/a/shrub_01) | Rico Cilliers |
| Woodland | [Shrub 02](https://polyhaven.com/a/shrub_02) | Rico Cilliers |
| Woodland | [Shrub 04](https://polyhaven.com/a/shrub_04) | Rico Cilliers |
| Woodland | [Grass Medium 02](https://polyhaven.com/a/grass_medium_02) | Rico Cilliers |
| Woodland | [Fir Sapling Medium](https://polyhaven.com/a/fir_sapling_medium) | Rob Tuytel, Rico Cilliers |
| Woodland | [Fern 02](https://polyhaven.com/a/fern_02) | Rob Tuytel, Rico Cilliers |
| Studio model environments | [Urban Street 01](https://polyhaven.com/a/urban_street_01) | Andreas Mischok |
| Studio model environments | [Tree Lined Driveway](https://polyhaven.com/a/tree_lined_driveway) | Dimitrios Savva, Jarod Guest |
| Studio model environments | [Suburban Parking Area](https://polyhaven.com/a/suburban_parking_area) | Jacopo Voltolina |

## Cockpit dimensions and reference images

[RM Sotheby’s photo gallery of a 1990 F40](https://rmsothebys.com/auctions/dd24/lots/r0036-1990-ferrari-f40/) was the main visual reference for the seat harness webbing, handbrake, three auxiliary gauges, steering wheel and metal shift gate. [Figure 31 of the 1991 parts catalogue](https://www.iw1axr.eu/Manuali_off/Catalogo%20Ricambi%20Ferrari%20F40%201991.pdf#page=94) lists the gear knob as part 103301. [Superformance’s parts page](https://www.superformance.co.uk/308/fittings.html) lists a 47 mm replacement for that part number and an original-style black knob. The factory diameter of the original knob remains unconfirmed. The model uses approximately 47 mm as a scale reference when matching perspective in close-up photographs. Using the four corners of the gate, both ends of its three slots and the centres of the two mounting screws, the plate was estimated to be about 103 mm long and 77 mm wide. These dimensions are reconstruction estimates. No measurements were taken on the actual car.

## Surface reconstruction

[Details of an original 1990 Ferrari F40](https://girardo.com/car/1990-ferrari-f40-17/) and [an F40 feature published by DK Engineering](https://www.dkeng.co.uk/press/1338926480-9c910818f74f7c8aeec37022b96b1213.pdf#page=7) describe how the weave of the composite material remains visible beneath the thin paint on some cars. The weave scale, dust specks, scuffs and degree of ageing were estimated visually. The project generated three material maps, `assets/Stock/Lacquer.png`, `Aggregate.png` and `Lint.png`. Their channels store values that control surface normals, roughness and local colour variation. The other photographic textures are listed in the table above.

## Vehicle and location references

- The starting model came from the user’s Skydive file. The production model rebuilds the body surfaces, glass, lights, cockpit, wheel assemblies and mechanical components. The main references for the car’s silhouette were [RM Sotheby’s 1990 F40](https://rmsothebys.com/auctions/dd24/lots/r0036-1990-ferrari-f40/) and [Revival Sports Cars’ overhead view of a 1988 F40](https://revivalsportscars.com/gallery/ferrari-f40/ferrari-f40-1988-classic-top-view-red/). The low-resolution reference photographs in `output/Checks/Study/` are for personal comparison. They do not appear in the film and are outside the scope of CC0. Omit these images when sharing the project or obtain permission first.
- Daylight reflections on the body panels and the appearance of the interior materials were based on [Road & Track / DW Burnett](https://www.roadandtrack.com/photos/g45022792/ferrari-f40-photos/) and [Hagerty / Andrew Trahan](https://www.hagerty.co.uk/articles/car-profiles/the-fever-dream-of-a-ferrari-f40/). The [Car and Driver road test data sheet](https://s3.amazonaws.com/amv-prod-cad-assets/files/ferrari-f40-archived-test-review-car-and-driverferrari-f40-full-story.pdf#page=7) informed the conversion between engine RPM and road speed. The reference cars vary in model year and specification, and the photographs differ in perspective.
- Circuit details were based on [PistonClick / Andrew and David Harbey](https://www.pistonclick.com/newpageecc91d16), [Porsche’s account of the Caracciola-Karussell](https://newsroom.porsche.com/en/2020/motorsports/porsche-nuerburgring-nordschleife-caracciola-karussell-22455.html), [photographs of Pflanzgarten](https://nring.info/nurburgring-nordschleife-corners/pflanzgarten/) and [the Nordschleife circuit guide](https://www.nordschleife-erfahren.de/streckenuebersicht/streckenverlauf/).
