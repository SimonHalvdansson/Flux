# Drawing a scene

How to draw a new landscape for Flux, or improve one that exists. No knowledge of the project is needed. The guide collects what was learned while 236 cities were added in December 2026.

Read these too:

* [`tools/HILLSIDE.md`](../../tools/HILLSIDE.md): art direction, cameras, file formats and both renderers. It wins where this guide differs from it, and the code wins over both.
* [`cities.md`](cities.md): directions for each city. [`research/`](research/README.md): facts with sources for 184 cities.
* [`log.md`](log.md): what was tried, measured and repaired, with reasons.
* [`viewer/README.md`](../../viewer/README.md): the studio, which shows every scene, the bake queue and the 3D models.
* [`tools/studio/`](../../tools/studio/README.md): helper scripts for checking and publishing.

## In short

A scene is one Python script, `tools/scene_ID.py`, that builds geometry in Blender. Cycles renders it in five lights: night, dawn, day, evening and dusk. The app shows either a painting with a depth grid, which moves slightly when the phone is tilted, or a real-time 3D model that turns a little from tab to tab. Both come from the same script.

1. Read the facts and choose the direction of view.
2. Make a draft file with the sky and the framing.
3. Build all five layers as plain boxes and fix the camera. Only then add detail.
4. Build the landmark, then the city, then planting, people, boats and lights.
5. Judge every preview at phone size. Ten to twenty rounds are normal.
6. Run the checks and look at evening, day, night, dawn and the outermost tab.
7. Queue the bake, look at the result, then register the scene in the app.

Run all commands from the repository root. You need macOS or Linux, Blender 5.3 as `blender` on the `PATH`, and Python 3.10 or newer with NumPy, SciPy and Pillow 11.3 or newer. Working files go to `build/`, which git ignores.

## What a good scene looks like

A small model of a real place, seen from a distance. It reads in one second at phone size, and a person who lives there recognises both the landmark and the horizon. It has five layers:

1. **Foreground** that leads the eye in: roofs, a park, a quay, a street in perspective. Never an empty plane.
2. **Middle ground** round the landmark: streets, people, trees, vehicles, boats.
3. **The landmark**: large, unmistakable, correctly proportioned.
4. **The city beyond**: at least three receding bands across the full width, broken up by streets, squares or water, with two to five real secondary landmarks at believable sizes and bearings.
5. **The setting**: the true mountains, hills, river, sea or farmland, in several overlapping planes, each a clear step paler and cooler than the one before.

The two worst faults are a landmark that sits on the horizon with a thin strip of washed-out roofs behind it, and haze that wipes out contrast. Strong silhouettes, layers and light matter more than small details.

Good examples in `viewer/thumbnails`: `madrid`, `naples`, `zurich`, `lisbon`, `milan`, `edinburgh`, `malmo`, `thessaloniki`, `ljubljana`, `karlsruhe`, `bari`. For lively water: `heraklion`, `haarlemmermeer`, `stavanger`, `haarlem`, `gdynia`, `helsinki`. Look at the neighbours of your scene in the gallery and make yours clearly different.

Rules of content:

* No company names, logos, protected figures or invented lettering.
* On the phone only water, leaves, flags and smoke move. Leave out everything that would look frozen beside them: leaping dolphins, balls in the air, jumpers, splashes. Boats with a wake, swimmers and gliding gulls are fine.
* Houses, boats, markets and festivals may be invented. Landmarks, their order and the terrain should be true.

## Facts first

Use, in this order: the research note, the paragraph in `cities.md`, your own knowledge. The note wins. What none of them settles stays plain and plausible, and belongs in a list of unchecked facts. Websites that refused automated access are listed in the [research folder](research/README.md) and stay off limits for tools.

**Direction of view.** Work out the bearing of the camera from coordinates and write it in the docstring. Then work out which side of each landmark faces the viewer. A church normally has its choir in the east. Choose the viewpoint so that the main landmark shows its front, or be clear that it shows its back. Several older scenes were mirrored because this step was skipped.

**Street direction.** If a street of the scene runs at `axis` from the x axis, the camera looks along the bearing of that street − 90° + `axis`.

**What fits in.** The lens sees only 11 to 15°, but the full frame stands for about 60° of the real horizon. `bd.panorama` does this conversion for summits. Things within about 35° to either side belong in the picture, things just outside may move in, and what lies behind the viewer stays out. The order from left to right counts more than the exact angles. Note how far you moved something.

**Colours and shapes.** Before drawing, recall the massing, the number of bays, storeys, towers and arches, the materials and what stands beside and behind the landmark. These are the things a local notices first.

## The files of a scene

| File | What it holds |
| --- | --- |
| `tools/scene_ID.py` | The drawing. |
| `viewer/drafts/ID.json` | A city that is not in the app yet: catalog entry, sky, landmark points, tree rows. |
| `viewer/catalog.json`, `tools/city_skies.py`, `TREE_ROWS` in `tools/model_layers.py` | The same values once the city is registered. |
| `viewer/roadmap.json` | The cities by population, with the scene that covers each. |

A scene script may use the shared modules, but scenes never import each other. To borrow something, copy it and adapt it. If a shared module lacks something, build it locally. A change to a shared module alters other scenes at their next bake, so check it with `tools/studio/fingerprint.py`.

`landscapes.py` puts `city_*`, `surface`, `material`, `mesh`, `box`, `rod`, `lamp`, `grid_mesh`, `water`, `group`, `xyz`, `up`, `rng`, `rand`, `choose` and `focus` into the namespace before it runs your script. Style: compact, readable Python, a short docstring with the place and the bearing, helpers before use, sections with `group('NN  •  Name')`. Local names for objects are welcome.

### The draft

`tools/studio/draft.py` writes one from a line `id|Name|Description|sun_x|water`. Example:

```json
{
 "catalog": {"id": "gyor", "name": "Győr", "description": "Where the Rába meets the Danube",
             "collection": "Cities", "portraitBias": -0.18, "landscapeBias": 0.118,
             "landscapeShift": -0.044, "perspectiveDistance": 190, "water": true},
 "sky": {"seed": 1198, "sun_z": 11.838, "sun_x": 6.5, "tint": "84a6dc",
         "evening": ["89ade3", "ffc58d", "fa8a73", 20, 0.676],
         "night": ["173060", "505287", "9c677a"], "depth": 1.44},
 "landmarks": [[0, -2.5, 6.47], [-2.86, -2.5, 0.97], [2.86, -2.5, 0.97]],
 "rows": [-39.5, -21.6, 1.7, 5.3, 8.4, 11.7]
}
```

| Field | Meaning |
| --- | --- |
| `portraitBias`, `landscapeBias` | Moves the crop up or down. A higher value shows more sky, so the subject sits lower. −.18 is usual in portrait, up to about .3 for tall landmarks. |
| `landscapeShift` | Moves the subject sideways in landscape, as a share of the width. Stay within ±.06. |
| `perspectiveDistance` | Metres from the eye to the subject, 150 to 260. |
| `water` | `true` if live water shows. See [Water](#water). |
| `sun_x`, `sun_z` | Place of the low sun and the side it lights. See [Light](#light). |
| `seed`, `tint` | Random seed of the clouds, and the colour at the top of the evening sky. |
| `evening` | Upper blue, horizon, cirrus colour, then stretch and opacity of the cirrus. |
| `night` | Zenith, middle, reflected light. |
| `depth` | Distance of the painted sky card, as a multiple of the orbit distance. 1.44 is usual, up to about 1.66 for a deep city. |
| `landmarks` | Four to six points on the main landmark (at least three): its top and both edges, as `[x, d, z]`. |
| `rows` | The whole list that `--rows` prints. Do not thin it out. |

## Camera and frame

**Coordinates.** Camera-local metres: `x` right, `d` away from the viewer, `z` up. `xyz(x, d, z)` converts to world space. The subject stands near the origin. Angles are radians in `city_kit`, `civic` and `backdrop`, degrees in `country_homes.Frame.child`.

**The frame of a city** is 42.24 × 44.7 m at the reference distance. The phone sees the middle 21 m. Landscape sees the full width and the middle 30.7 m of the height. The widest framing shows 1.08 times that. Everything has to hold up to the edges of the full frame, corners included, plus a few metres for the movement of the camera.

**Where things land.** `u` runs from left to right, `v` from top to bottom, both 0 to 1.

| Height `v` | What the phone puts there |
| --- | --- |
| to .28 | Only sky. A slim spire may poke in. |
| .075–.235 | Price |
| .262–.305 | Time |
| .323–.607 | The landmark. Its points must also lie at `u` .03–.97. The previews mark .33 and .60 in red. |
| .48–.61 | The part that is seen best |
| .625–.90 | Chart, on a translucent card |
| .90–1 | Visible again |

Landscape does not show the lowest part. A 16:10 tablet ends at `v` .757 of the full picture (row 871 of 1150), a 20:9 phone at .676 (row 777). Large things in front therefore stand above .75, with their hulls whole.

**Setting it up.**

```python
aim_camera(xyz(...), pitch, 480)   # eye, degrees downward, sky at 480 m
import backdrop as bd              # after aim_camera, it reads the camera
```

* Look down 9 to 15°. Below 9° the city is a strip. In Gdańsk a change from 8.1° to 9.4° moved the landmark by .003 and gave the city a third more height.
* To flatten the perspective, move back and raise `perspectiveDistance` together.
* Set `sc['orbit_target']` to a world point if the landmark stands away from the origin.
* Begin ground and water at about row 1.07 of the frame, well below the picture. The first tab shows that strip when the phone is tilted. Leaves and paving do not fill it, they need ground below them.

**Scale.** An adult is .38 m tall, a storey .6 to .9 m. Houses may be small, but doors, people and vehicles must match each other.

## The five layers in practice

**Foreground.** One piece of near shore, terrace, roof or park that frames the picture. Buildings near the camera must look finished, also those beside the main street: clay tiles with `city_pantiles(name, tone, shade)` or a lived-in flat roof with a parapet, textured walls, and no haze. In parks, plant groups of two or three kinds and sizes with clearings between them, let people use the clearings, and lead a path towards the landmark. Use several greens and light leaves. Dark, equal trees at equal distances were the weakest fronts of all.

**Middle ground.** Follow the real street pattern and local materials. Vary widths, heights, colours, roofs and setbacks of repeated houses. Everything touches the ground: no gaps under steps, no trees in walls.

**Landmark.** Give it a lit and a shaded face. Its roof should break the line of the city behind it.

**City beyond.** Use `bd.City` (next section). Shrink monuments like the houses round them, then enlarge the two or three that matter until they read on the phone.

**Setting.** Use `bd.mountains`, `bd.hills`, `bd.plain` and `bd.water` with the real outline. Ranges at `d` 118 to 210 fit in front of a sky at 480 m.

Building blocks for the near layers:

| Module | Use |
| --- | --- |
| `city_kit.py` | `city_house`, `city_lamp`, `city_tree`, `city_quay`, `city_rail`, `city_planter`, `city_paving`, `city_bond`, `city_pantiles`, `city_parts` for own models |
| `city_districts.py` | `District` for rows of older houses, `clear=(d0, d1)` keeps the near ones free of haze |
| `civic.py` | `strollers` (people), `saloon` (cars), `rings`, `lathe`, `arch`, `frieze`, `ribbed_roof`, `palm_stem`, `tricolour` |
| `city_plots.py` | `Plots` keeps houses, trees and furniture apart, `fit_plot` fits a turned house into its plot, `tramway` lays rails, paving and wire along one path |
| `country_homes.py` | Detailed country houses, pantiles, planters, broadleaf trees, cypresses, lanes |
| `hillside.py`, `landscapes.py` | Camera, sky, suns, materials, meshes, water, `TreeSpan`. Shared by all scenes. |

## The backdrop kit

`tools/backdrop.py` draws layers four and five. Its docstring has an example for each family. Complete worked examples: `horizon()` in `scene_wroclaw.py` (city, river, ranges), `scene_nice.py` (hills with villas, Alps), `scene_gdansk.py` (old town, shipyard, sea), and all of `scene_ljubljana.py`.

| Job | Call | Notes |
| --- | --- | --- |
| Fill the frame behind the landmark | `bd.City(name, seed, near=, far=, top=, level=, turn=)`, then `.fill()` | `fill` comes last, after everything is placed |
| First row nearer than the point where the ground starts to fall | `start=`, for example `start=-24, near=16` | The ground is flat up to `near` |
| Keep the city out of your own streets | `.reserve(x, d, w, l, turn)` or `.fill(where=lambda x, d: ...)` | `apron=.5` closes gaps along the jagged edge, but not beside open water of your own |
| Secondary landmark | `town.put(bd.church(...), *town.spot(u, top), turn, flood=.3)` | `spot` finds the ground at a place in the frame |
| Own detailed model | `town.put(b, x, d, turn, scale=.8)` | Any `city_parts` batch |
| Districts by place | `fill(kinds=lambda x, d: 'old' or 'quarter' ...)` | old, quarter, villas, estate, industry, park, square, field, copse, village, None |
| Southern or northern look | `rise=.17, roof=('hip','flat'), cypress=.24, pines=.22`, or `rise=.6, old=('gabled','gabled','gable')` | |
| Town on a shore | `fill(where=ashore, fit=True)` | `where` alone decides by the middle of a block, so blocks reach over the shore |
| Town on a slope | `fill(drape=True)` | Lays the floor of each block over the hill, at five times the triangles for the streets |
| River, island, avenue | `town.river(points, width)`, `town.island(...)`, `town.avenue(...)` | Before `fill` |
| Mountains | `bd.mountains(name, profile, d=, foot=, haze=, snow=)` | `profile` is a list of (`u`, height) in frame metres |
| Wooded hills, headlands | `bd.hills(...)`, `lights=70` for villages | `.crest(u)` gives a point for a castle or a mast |
| Farmland | `bd.plain(name, seed, near=, far=, level=, top=)` | Fields, hedges, copses, villages. Painted. |
| Sea or lake to a crisp horizon | `sea = bd.water(...)`, `sea.put(bd.ship(5., 'ferry'), *sea.spot(u, top))` | Islands and far shores: `bd.hills` with `foot` equal to its `top` |

Here `u` is metres right of the centre on the reference plane (the phone shows about ±10.5, the full frame ±21), and `top` is the fraction from the top of the full frame.

**Monuments:** `church` (heads spire, needle, onion, helm, dome, pyramid, crown, tiers, tent), `tower` (`sides=16` round, `head='merlons'` keep, `top=1.4` water tower), `domed`, `castle`, `column`, `hall` (stations, markets, hangars), `skyscraper` (styles glass, stone, ribbon, fins, slab, round; crowns mast, twin, pyramid, slope, steps, sail, ring, notch), `tv_tower` (`lattice`, `ball`, `legs=3`), `chimney` and `cooling_tower` (`steam=` height of the plume), `gasometer`, `headframe`, `gantry`, `crane` (harbour, slewing, tower), `turbine`, `windmill`, `lighthouse`, `ferris_wheel`, `stadium`, `bridge` (arch, stone, suspension, stayed, truss, beam) and `ship` (cargo, container, ferry, cruise, tug, sail). All take their height or length in metres first. They stand on z = 0 and face the viewer at `turn=0`.

### Values that looked right

| | near / far / top | storey, pitch, cell | shrink | haze | ranges: `d` (haze) |
| --- | --- | --- | --- | --- | --- |
| Wrocław | 16 / 100 / .437 | .6, .43, 9.4 × 8.3 | .4 | .05–.5 | 160 (.3), 180 (.43), 205 (.5, snow) |
| Nice | 34 / 112 / .405 | .62, .46, 9.6 × 8 | .42 | .05–.42 | 158 (.27), 182 (.38), 208 (.43, snow) |
| Gdańsk | 14 / 104 / .42 | .82, .49, 11.2 × 9 | .36 | .04–.5 | 118 (.26), 136 (.47), sea 80–170 (.16–.46) |

* `top` for the last row of houses: .42 to .437, or .405 below high hills. Roofs end about .015 higher.
* `storey` is a little less than a floor of your own nearest houses. `turn` is the bearing of the streets and never 0, otherwise every street points at the viewer.
* Height in the frame is metres × `lens.scale(d)`: .70 at `d` = 20, .60 at 60, .50 at 110. A monument starts at real metres × .16 × `town.size(d)`.
* Haze of ranges: .15 to .3 for near hills, .25 to .5 for the mountains a city is known by, .65 only for a last faint plane. Check it by day, when haze costs the most contrast. Landmarks may have less haze than their distance asks for.
* `sky` is .05, .12, .18 from near to far. The `foot` of a range is .0005 to .003 smaller than the `top` of the ground in front of it.
* Night: `flood=.2` to `.5` on churches, castles and cranes only, `lit=.28` to `.36`, five to seven real lights per city. `glitter=3` for a sea below the sun.

### Cost

A city across the full frame has 30,000 to 50,000 triangles in blocks, 30,000 to 44,000 in trees (hidden ones are left out) and 3,000 to 13,000 in streets. A church has 500 to 1,300, a hall or tower below 600, a truss bridge 2,300, a plume 700. A range has about 60,000, but it is painted sky and costs nothing in the app. `town.stats()` prints the numbers. `paint=60.` moves everything beyond 60 m into the painted sky, which saves its triangles at half the sharpness.

### Pitfalls of the kit

* Call `put`, `reserve`, `river`, `avenue` and `hill` before `fill`. A `hill` outside the area of `where` stays bare.
* A house of three storeys hides 15 to 20 m of ground behind it. A river or avenue only shows when it runs away from the viewer, or when water or lawn lies in front of it.
* Put the best things of the horizon within `u` ±9 and check that they do not cover each other (`--zoom .26 .33 .86 .47`).
* Hills that rise from open water need `skirt=0`, otherwise the strip below their foot shows on the water. `skirt` may be a function: `skirt=lambda u: 0 if u > 4 else 2.6`.
* The towers of a `church` stand at its front. Turned by a radian, the spire is .35 h beside the centre of the plot.
* Place a batch with brick bonds with `bd.put(...)` and set `ob.scale`. `scale=` would enlarge the bricks.
* When the city replaces old rows of houses, ridges or trees, delete those. End your own ground where the city starts, put the city 3 cm lower and look at the seam with `--plan`.
* Far things such as turbines, masts and chimneys must stand on the ridge behind them: `hills(...).crest(u)`, a little sunk in. Otherwise they float.
* Ground between hazed houses needs the haze of those houses (`District.tone(material)`), or it shows as a black line.
* `fill(lamps=6)` can light a single roof glowing red. Look at the night picture, and use `lamps=0` if it happens.
* `City.river` has its own water. To carry a near river on into the distance, draw the far part as a strip of the scene's own water and keep the city off it with `where=`, as `scene_graz.py` does.
* A few plumes per city are enough.

**Clouds with a shape** need `Wolkenbank` in the name of the object (`Valley • Wolkenbank 1`). The baker then knows that real sky shows below them. With another name their colour runs down behind towers as pale columns. Example: `wolk()` in `scene_haarlemmermeer.py`.

**Northern lights:** `bd.northern_lights(curtains, seed=, d=262., glow=1.15)`, once, at the end of the scene. A curtain is (`u0`, `u1`, foot, height, share), with foot and height as fractions of the frame. `d` must lie behind the farthest painted mountain. Keep the folds soft: hard vertical edges in the sky cost the hills below their sharpness.

## Names decide the layer

The phone model treats objects by their names (`tools/model_layers.py`).

| Table | Effect | Names |
| --- | --- | --- |
| `DISTANT` | Painted on the flat sky card, no triangles in the app | `Valley …` (the usual one), `Sierra`, `Low woods`, `Wooded ridge` … |
| `LAND` | Open ground with its own texture | `Field`, `Crop rotation`, `Road bed`, `Gravel`, `Compacted gravel`, `Wheel tracks`, `Open forum`, `Worked earth`, `Plain`, `Shore`, `Bank` … |
| `SWAYING` | Ground that moves a little, like grass | `Field`, `Crop rotation`, `Farm pasture`, `Farm parcels`, `Forum meadow`, `Campagna`, `Headland` … |
| `COVER` | Painted on the ground below, no geometry in the model | `Ground cover …`, `Marble tiles …`, `Heather` … |
| `CROWNS`, `FLOWERS` | Leaves, as transparent patches | `Crown clusters`, `Summer leaves`, `Lime trees`, `Plane trees`, `Bougainvillea` … |
| — | Smoke in front of the sky | `NAME • steam` |

* Give large open ground exactly one name from `LAND`, with nothing after it. `Field • meadow` counts as a building and takes texture away from the houses: in Reggio Emilia this cost a third of their sharpness (33 instead of 48 px/m). `python tools/studio/landfit.py ID` must end with an empty list.
* Use `Road bed` or `Gravel` for anything firm, because `Field` sways.
* Never lay `COVER` over a slab, quay, step or street of the kit. The slab below bakes black. End the patch where the slab begins, let the slab lie above it, or give the inlay an ordinary name.
* Start a tree whose leaves share batches with others with `span = TreeSpan(x, d, z, leaves, branches)` and call `span.finish()` after its last leaf. It keeps the crown in one layer.

Some scenes need a row in a shared table:

| Table | When |
| --- | --- |
| `TREE_ROWS` in `model_layers.py` | Always. A draft holds them as `rows`, registering moves them. |
| `HAZY_WATER` in `model_layers.py` | A paler copy of the water material for a river far away |
| `PARKS` in `model_layers.py` | Twigs of near trees hang in front of the camera |
| `TWO_LEVELS` in `pack_models.py` | Paving at two heights that must both show |
| `VEILS` in `pack_models.py` | White smoke or spray looks too thin in the model |
| `MIRRORS` in `pack_models.py` | A tower stands in still water in front of the viewer, and its image has to follow it |
| `RIVER_BANKS` in `pack_models.py` | Reflections of boats or banks smear on the outer tabs |
| `PLAINS` in `bake_models.py` | Painted fields run on below modelled ones and show as a dark band |

## Water

Water needs the same answer in four places: the name of the material in the scene (`Fjord`, `Seine`, `Tagus`, `Whitewater` or a name in `HAZY_WATER`), `"water": true` in the draft or catalog, `hasWater` in `AppearancePreferences.kt`, and the first channel of `motion.mask`. Registering takes care of the last two.

* It must show both in the phone's portrait picture and in the landscape picture. If only a small or still pond exists, use `material('Fjord').copy()` and leave out `"water"`.
* It must reach as far as anything that stands in it, and nothing painted may lie below it.
* Give it its own rows of mesh, not one long quad. Keep the grid regular where you can: Cologne's Rhine, cut to its banks from a fine mesh, alone had 282,000 triangles.
* Let it run on below the bank by more than one cell of its mesh (.8 m in Ulm). Otherwise bare spots appear along the edge.
* Let a bank or quay wall reach well below the surface everywhere, also where the river sinks with the plain. Otherwise one looks underneath it on the outer tabs.
* A far sea can be `bd.water(...)`, which is painted. A far river of the scene should be live water, with a hazy copy of the material.
* The reflection of the sun follows `hillside.sunset` and `hillside.sunrise`. Never tie it to a number. `bd.water(glitter=)` does it by itself.
* Ice is no water: leave out the flag.

## Light

**Side of the sun.** The evening sun belongs in the west. If the camera looks anywhere between 90 and 270°, `sun_x` is positive (right), otherwise negative (left). At dawn the sun stands mirrored. Countryside scenes keep both suns on the side given in `hillside.py`.

**Place of the disc.** On the phone it stands in open sky below the time card, at `v` .314 or lower, clear of towers, flags, trees and hills. If the skyline is too high for that, it goes into the gap between price and time, at .236 to .263. `|sun_x|` lies between 1.5 and 8.6. `--check` prints a `SUN` line for evening and dawn and suggests free values. A covered dawn sun is only a remark.

**Night.** Windows need `glow` materials. Streets need `city_lamp(...)`, most of them with `power=0` (the panes shine but light nothing). Use 40 to 90 real lights in all, never more than 90. Lanterns, strings of bulbs and lit windows on the water look good and cost nothing if they glow without a light. The night picture must read as a lit city with a visible horizon.

**Exposure.** Check that white walls are not blown out in the evening and that the day picture keeps its contrast in the distance.

## People, boats and traffic

* `strollers(label, seed, paths, palette, scale=.38)` puts pairs and small groups on the walks. `ground=` sets their feet on a slope.
* Boats lie in the water, with the hull a little below the surface. They have a waterline, a deck, windows that glow at night, a lamp or two and people. A moving boat has a wake. A moored one has a line to a post, a ring or a buoy. Examples: `wakes()` in `scene_heraklion.py`, `schip()` in `scene_haarlemmermeer.py`, `yacht()` in `scene_kiel.py`.
* Use the boats, colours, piers and mooring posts of this place, not a generic marina.
* Put boats of clearly different size on a loose diagonal that leads to the landmark: one large, two or three middle ones, several small ones. They point in different directions, stand in no row and grow towards the viewer.
* Trams, cars and trains stand still, so they must look parked or at a stop. London and Berlin have a separate moving vehicle, see `HILLSIDE.md`.
* Check each vehicle and each long foundation at both ends: a rigid body on a curved or sloping street floats at one of them.

## Limits

| | |
| --- | --- |
| New city | 600,000 to 900,000 triangles |
| Authored maximum | 1.1 million: architecture 420,000, leaves 520,000 (some older scenes have more, up to 2.6 million) |
| Objects | Fewer than 900 |
| Real lights | 90 |
| Phone model | The packer stops at 400,000 triangles. Aim for 90,000 to 230,000. `tools/studio/modelsize.py ID` predicts it. |
| Atlas | 2048 × 3584 pixels |
| Tree rows | Usually 12 to 22, at least 2.5 m apart. With too few, black leaves stand in front of roofs and water. |
| Files per city | 5 to 10 MB |

## Traps

**Two faces in one plane.** Two visible faces that look the same way in exactly one plane take each other's light and bake black, as specks, dashes or triangles. Usual causes: paths that cross at one height, a beam drawn once from each end, a coping level with its wall or with the paving, a plinth or annexe flush with the wall beside it, a parapet that starts below the roof, lattice bars that cross in one plane, two railings that share a corner post. Lift one of the two by 4 mm (a coping beside paving by 12 mm), end it at the other, or draw it once.

**Folded faces.** A four-sided face that folds over itself bakes wrong. The usual cause is the ridge of a hipped or mansard roof on a narrow house. Write its half length as `max(.03, a-.8*b)`, never as the bare difference. `python tools/studio/folded.py ID` lists such faces.

**The sky card.** The phone draws the painted sky as a flat card at `depth` times the orbit distance. Buildings behind it disappear. The farthest modelled part must stand at least 1 m in front of it, otherwise raise `depth`.

**The card ends somewhere.** The last tab with the phone tilted shows up to 2.3 m more of the card than the picture does. A plain, sea or painted district that stops where the city hides it leaves a pale strip there. Carry your own distant ground 3 to 5 m of the frame further down behind the city. `mountains()` and `hills()` do this by themselves.

**Modelled ground below painted things.** If a plain or lawn of the model runs on below a painted town, its far end shows as a dark band on the last tab. Split the ground where the painting begins and name the far part `Valley • …`.

**Paving at two heights.** Paving that lies less than 17 cm apart in height is pressed into one plane in the model, and whatever lies on the lower one disappears: rails, a turntable, a mosaic. Use one height.

**Edges of ground.** Where ground ends at a wall, let it reach a few centimetres below the wall. Paving ends at an edge or shore and does not run on over a river bed.

**Glass behind bars.** Avoid thin bars exactly at a quarter, a half and three quarters of a pane. The baker once lost the glass behind such bars. It now looks at more places, but small panes can still suffer.

**Hollow things.** A turret or chimney without a floor inside looks black from above.

**Roof ends.** Give the open end behind a neck gable or a parapet a wall, otherwise a dark slit shows beside it.

**Smoke.** Smoke over a modelled stack comes from `chimney(steam=)` or `cooling_tower(steam=)`. It is a layer of its own at the distance of the stack. A direct `plume()` lies on the sky card and belongs to stacks placed with `paint=True`. Over a modelled one use `plume(..., paint=False)`.

**Large models of far things** stretch the box in which the corners are rounded (to 2–5 mm). Paint what is very far away.

## Checking the picture

```sh
python tools/preview_scene.py ID                            # evening, about 7 to 12 s
python tools/preview_scene.py ID --phases evening day night # several lights from one build
python tools/preview_scene.py ID --zoom .2 .25 .8 .5        # close-up, fractions from the top left
python tools/preview_scene.py ID --far                      # outermost tab, phone fully tilted
python tools/preview_scene.py ID --plan                     # layout from straight above
python tools/preview_scene.py ID --check                    # no picture: triangles, lamps and all verdicts
python tools/preview_scene.py ID --rows                     # depth cuts between the rows of trees
python tools/preview_scene.py ID --overlaps                 # faces in one plane
```

`--tag=-before` keeps a picture from being overwritten, `--height` and `--samples` change the quality, `--wide` shows the separate landscape layout of houses and energy scenes. Three scenes are built at once at most and the renders take turns, so a run may wait. Ask for several lights in one run. "Insufficient Memory" from Metal means that too many renders ran at once: try again.

Pictures land in `build/previews`. `ID-full-PHASE.jpg` is the whole frame with guides for the phone and the landscape band. `ID-phone-PHASE.jpg` is what a phone shows, with the areas of price, time and chart shaded. Judge depth on the phone picture and the corners on the full one. The low sun and all verdicts use the standard framing of the phone, which is about 1.24 times larger than the widest one.

`--check` prints one line per verdict. All must end in `ok`. Some older scenes fail a check that is newer than they are, so run it before a change as well and compare.

| Line | Question | If not |
| --- | --- | --- |
| `LANDMARK` | Do the points land between time and chart, on two shapes of phone? | Move the camera, the bias or the points |
| `DEPTH` | Does the farthest modelled part stand before the sky card? | Raise `depth` to the value it names |
| `CARD bare sky` | Does sky show between city and painted distance on the last tab? Less than .8 m or a quarter of the width is fine. | Carry the painted ground further down |
| `CARD ground under the painted distance` | Does modelled ground run on below the painting? | End it there |
| `CARD bare strip`, `CARD bare places` | Does ground cover the lower edge and the sides on every tab? | Extend ground and water |
| `COVER` | Does a ground patch lie on a slab (from 150 px)? | End the patch |
| `SMOKE` | Does smoke stay on its stack (under .95 m)? | `paint=False` |
| `WATER` | Do material and flag agree, and does water show in both pictures? | Set the flag, or use a still copy |
| `SUN` | Is the low sun visible in the evening and at dawn? | Copy the suggested values |

`LANDMARK`, `DEPTH` and `WATER` also print with every preview. For houses and energy scenes only triangles and lamps are counted.

`--overlaps` gives the pixels of the finished painting (3456 × 3657) at stake in each pair of faces. Its first line must end in `ok`, so mend every pair of 250 px or more and leave the many tiny ones.

`python tools/studio/review.py ID` runs all of this, stores the tree rows in the draft, predicts the size of the phone model, looks for folded faces and lays the pictures out on one sheet. `facesat.py`, `pick.py`, `where.py` and `spot.py` in the same folder answer what stands at a point.

Before you finish, look at each light at phone size and ask:

* Does it read in one second? Is there depth, and does each layer stand off from the next?
* Is anything empty, floating, repeated, overexposed or muddy? What about the corners?
* Does the night have a horizon? Does a roof glow red?
* Do the landmarks agree with the facts once more: number of towers, colour of the roof, order from left to right?

## Improving a scene that exists

Take a preview of each light with `--tag=-before` first and compare against it. `python tools/studio/frontsheet.py ID` lays the old and the new foreground out on one sheet. Keep the camera, the landmark and the water if you can. Values of a registered scene live in the shared files: `python tools/studio/skyrow.py ID --sun X Z --depth D --rows "(...)"` changes them. The framing points stand in `SceneAssetsTest.kt`, so note old and new values when the camera moves. Do not lower the depth of the sky card in Palma, Utrecht, Mannheim, Łódź, Gdańsk or Graz, where the city reaches almost up to it.

**A deeper backdrop.** Replace thin strips of roofs with a `City`, real secondary landmarks and true terrain. Delete what the new layers hide. Heavy scenes above a million triangles must not grow. Give new `rows` if trees or the camera change.

**A livelier front.** Good when half of the picture is bare water, plain lawn or a park of equal trees.

* One piece of near shore in a lower corner or along the lower edge, with people on it. It takes a fifth to a quarter of the water, runs on below row 1.07 and past the side of the frame, and stays lower than the line of sight to the far shore.
* A few boats of different size, as described above. A third to a half of the water stays calm. The reflection of the landmark and the path of the sun stay free.
* Something good in the phone's strip above `v` .61, and the full width lively from side to side.
* At most eight new real lights, none if the scene already has 90, and at most 70,000 triangles more. When an old park is replaced, aim for 1.0 to 1.2 million in all and at most 450,000 in leaves. Most scenes became lighter: Varna went from 2.68 to .94 million.
* Do not touch the mesh, material or name of the water, the sky or anything behind the front.

**Only the 3D model.** If the drawing did not change but the baker did, light the architecture again: `python tools/scene_queue.py add ID --surfaces`.

## Countryside and energy scenes

They work like the cities, with these differences:

* Portrait and landscape are two compositions: 21.009 × 44.7 m and 34.56 × 30.72 m. Check both, `--wide` shows landscape. Wind, oil, coal, gas, biogas, solar, csp and geothermal have a model for each, the others share one.
* Plain ridges (`Valley 0` to `Valley 4`) come from `foothills()` in `hillside.py`. Hide the ones you replace from your own script and draw better ones under names that start with `Valley • `. The sun stands just above the ridge line, so keep the horizon at about the same height there.
* Leaves, grass and bushes are a layer of their own. Use the names and materials the scene already has.
* Turning and drifting parts come from tables (`turbines.csv`) and from names such as `Wind • …`. Do not add any. Far turbines are still, small and painted.
* The sky card stands at a fixed multiple of the orbit distance: polder 1.54, solar 1.08, oil 1.195, loch 1.49, hydrogen 1.56, wind 1.46, hydro 1.42, beacon 1.34, wave 3.75, offshore 4.9, the others 1.85. In the gas scene it stands at `d` = 37. Put distant things into objects with a `DISTANT` name.
* Not more than ten extra real lights. Keep the sky calm enough for the price.
* `hillside.py` draws the alpine scene itself and then runs `scene_alpine.py`.

Subjects for the distance of each of them are in [`cities.md`](cities.md#countryside-and-energy-scenes).

## Checking a drawing against its research note

When a note arrives after the drawing:

* **Mend** what a local would notice: the number of towers, arches or gables, the colour of walls, roof or cap, round or square, two landmarks in the wrong order for the direction of view, water or a hill on the wrong side, a front that faces the wrong way, the sun on the wrong side, a missing main feature, lettering of a company.
* **Mend if it takes a few lines:** the colour of a secondary building, the number of spans, a missing spire.
* **Leave** things that were moved nearer, distances pressed together, invented houses and small details. All these pictures work that way.

## Handing it to the baker

```sh
python tools/studio/review.py ID                            # last checks
python tools/scene_queue.py add ID                          # queue the scene
python tools/scene_queue.py run                             # start the worker if none is running
python tools/studio/round.py 1 90                           # wait, compare, lay out the sheets
python tools/register_scene.py ID --stage build/iteration/stage --pack PACK
```

A bake takes 11 to 20 minutes per city. Do not edit a scene while it is being baked. The result lands in `build/iteration/stage`, so nothing reaches the app before it has been looked at. `register_scene.py` copies the pictures into the pack, moves the draft into the catalog, sky and tree-row tables, and adds the Kotlin entry, the string and the framing test. Without `--pack` it lists the packs of the same country. `python tools/scene_paths.py ID` prints the folder of a scene, and `--move ID PACK` moves it.

Look at these before you publish:

* Painting and model side by side, in all lights (`boards.py`), and the outermost tab with the phone tilted both ways, by day and by night (`tabs.py`).
* `edgetest.py ID`: the same test of the lower edge as in the Android tests.
* `veils.py`: smoke and spray as dense as in the painting. If not, add a value to `VEILS` (2 to 4.5) and pack again.
* `blackwhy.py`, `holes.py`, `missing.py`, `floating.py`: black specks, gaps, lost panes, things that hang in the air. Many reports are harmless. Enlarge the spot with `blackcrop.py` or `zoomin.py` and judge by eye.

A small fault in the model often needs no new bake: `sh tools/studio/packstage.sh ID` packs the existing passes again in about a minute. Ground hidden behind the horizon can be marked again in seconds with `bake_models.py --only behind`, the water masks with `masks.py`, and `nearedge.py` stretches ground that ends too early.

At the end run the packer's tests (`python -m unittest test_pack_models` in `tools/`) and `SceneAssetsTest` and `ModelRendererTest` in the app. `python tools/studio/release.py ID` does all steps after the look in one go: copy, register (a new city needs `--pack PACK`), tidy up, test and log. `python tools/studio/finish.py ID` does the first two steps, review and queue, and marks the scene as ready on the status page.
