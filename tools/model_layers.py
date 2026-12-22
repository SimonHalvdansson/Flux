"""Level of detail and material passes for the miniature models.

By default an object is architectural geometry. Only explicit selections are
flattened onto their supporting surfaces (short grass, gravel and pavers),
baked as foliage cards or included in the painted mountain backdrop. Keep
the moving, reflective and translucent surfaces separate from their neighbours.
"""
import re

PROOF_RESOLUTION = 27
FULL_RESOLUTION = 44

# These sets have different layouts or cameras on large displays. Everyone
# else can use a single authored model with the union of the two frusta.
TWO_SETS = {'wind', 'oil', 'coal', 'gas', 'biogas', 'solar', 'csp', 'geothermal'}
WIDE_SET = {'alpine', 'city', 'beacon', 'hydro', 'nuclear', 'offshore',
            'hydrogen', 'wave', 'vineyard', 'polder', 'tuscany', 'loch', 'azulejo'}

# These city views look across a park. Reserve more of the fixed atlas
# for overlapping rows of leaves along the approach to the landmark.
PARKS = {'valencia': 1344, 'hanover': 1712, 'sintra': 1536, 'belgrade': 1344,
         'frankfurt': 1568, 'espoo': 1360}

# Tag values are shared with ModelShaders.kt. 1..126 are flexible branches,
# 128..255 are amounts of free cloth measured from the hoist.
GLASS, VEHICLE, LAMP = 256, 257, 258
WATER, FALL, FOAM = 259, 260, 261
GRASS, FOLIAGE, STEAM, SKY = 262, 263, 264, 265
PAVING = 266
GLAZING = 267
TERRAIN = 268
SWELL = 269
HALO, BRIGHT_HALO = 272, 273
REFLECTION = 512

# Intermediate tag for closed, outward-facing rock meshes. The packer
# removes hidden facets and emits the normal TERRAIN material.
STONE = 271

# Water level and the far limit of the uninterrupted lower channel. These
# two scenes share the broad banks in landscapes.py, with stationary water
# geometry across both crops. Leave a margin at the dam and at the headlands.
CHANNELS = {'hydro': (-1.62, 12.), 'beacon': (-1.33, 40.)}
ROCKS = {
    'genoa': ('Santa Chiara • shale ledges','Santa Chiara • cuttings',
              'Firpo • tide pools','Punta • rocks and spray'),
    'sintra': ('Serra • weathered granite','Serra • split granite'),
    'espoo': ('Silokallio', 'Kivet'),
}

# Keep slopes that meet the water or support buildings at their true
# depth so they stay attached to the shoreline and streets during a tilt.
NEAR_RIDGES = {
    'sintra': ('Wooded ridge • Downs', 'Wooded ridge • Monte da Lua'),
    'bilbao': ('Wooded ridge • Pagasarri',),
    'novisad': ('Wooded ridge • Salaši',),
    'espoo': ('Wooded ridge • Kaskisaari',),
    'zagreb': ('Wooded ridge • Valley • Sljeme 0',),
}

# Paint only the distant silhouettes onto the horizon. The structures in
# front of them (including all the wind turbines) retain actual depth.
DISTANT = (
    'Sky', 'Afterglow', 'Valley ', 'Pentland Hills', 'Sierra', 'Low woods',
    'Alpine relief ', 'Oslo hills', 'Wooded ridge',
    'Far mansards', 'Thames skyline',
    'Lakeside villas',
)
# Dense, tiny surface detail is included in the material of its parent.
COVER = (
    'Heather', 'Ground cover', 'Ornamental grasses', 'Headland sward',
    'Low pasture', 'Dry thyme', 'Arctic grasses', 'Wind • foreground oat grass',
    'Wind • Esparto grass', 'Wind • Sea lavender', 'Wild oats', 'Wind • Silks',
    'Wind • Meadow flowers', 'Stubble rows', 'Hayfield', 'Maize stand',
    'Marram fringe', 'Shale chips', 'Almada • villas', 'Ivy and gorse on Castle Rock',
    'Ledge scrub', 'Hillside scrub', 'Marble tiles',
)
# These use the underlying authored topology with a continuous surface chart.
LAND = (
    'Sloping meadow', 'Alpine pasture', 'Continuous park', 'Shore turf',
    'Keeper’s island', 'Outer skerry', 'Wooded shore', 'Gorge', 'Abutment', 'Fieldstone',
    'Headland', 'Canal bank', 'Sedge meadow', 'Towpath', 'Quay coping', 'Coal stockpile',
    'Windward bluff', 'Lava field', 'Mossy clinker', 'Glacial valley', 'Sunlit hillside',
    'Bank', 'Shore', 'Sea thrift', 'Fine shingle', 'Worn stone', 'Tower apron',
    'Northern shore', 'Plain', 'Channel', 'Crop rotation', 'Wheel path',
    'Access track edge', 'Compacted gravel', 'Mirror field', 'Service lane',
    'Farm parcels', 'Farm pasture', 'Contour field', 'Wheel tracks',
    'Worked earth', 'Gravel', 'Forum meadow', 'Field', 'Road bed', 'Open forum',
    'Campagna', 'Hand-laid limestone paving', 'Castle hill', 'Allée',
    'Castle slopes and paving', 'Paris basin', 'Paris quay fill', 'Castle Rock • dolerite',
    'Tilted faces of the dolerite plug',
    'Almada • hillside', 'Almada • promontory', 'Setts • mortar', 'Grouted joints',
)
# The blades and ears of grain move very slightly in their surface maps.
# Keep footpaths, stonework and gravel fixed beneath passing vehicles.
SWAYING = {
    'Sloping meadow', 'Alpine pasture', 'Continuous park', 'Shore turf',
    'Keeper’s island', 'Sedge meadow', 'Windward bluff', 'Sea thrift',
    'Sunlit hillside', 'Crop rotation', 'Farm pasture', 'Forum meadow',
    'Farm parcels', 'Campagna', 'Field', 'Headland',
}
# Tree crowns and translucent particles get their own clean alpha pass.
# The fine twigs belong to the crown. Large trunks and planter boxes remain
# part of the architecture, along with all the buildings behind the trees.
CROWNS = (
    'Crown clusters', 'Pine foliage', 'Woodland fringe', 'Birch canopy',
    # The far Alpine firs span 200 m of depth. Keep those as meshes
    # behind the nearer woodland so their tips separate from the ridge.
    'Woodland behind the house', 'Orchard canopies',
    'Summer leaves', 'Forest canopy', 'Wind • Poplar leaves', 'Macchia canopy',
    'Wind • Coastal foliage', 'Headland • pine and olive crowns', 'Bank scrub',
    'Olive crowns', 'Coastal woodland', 'Chestnut avenue', 'Lime avenue',
    'Riverside avenue', 'Chestnut canopy', 'Avenue foliage', 'Orchards', 'Museum gardens',
    'Linden canopy', 'Bjørvika street trees', 'Old Town rowans',
    'Kampa • leaves', 'Prague • orchard leaves', 'Kampa • linden shade',
    'Prague • orchard shade', 'Pinus pinea', 'Evergreen canopy', 'Garden trunks',
    'Avenue of plane trees', 'Plane trees', 'Promenade leaves', 'Lime trees', 'Courtyard trees',
    'Copper beeches and limes', 'Gallery lindens', 'Laranjeiras', 'Jacarandá',
)
FLOWERS = (
    'Geraniums & hydrangeas', 'Terrace flowers', 'Sedum & catmint', 'Boxwood',
    'Hydrangea ', 'Town • hydrangeas', 'Scarlet geraniums', 'Olive leaves',
    'Spree • laurel', 'Trailing flowers',
    'Terracotta • courtyard gardens', 'Bougainvillea', 'Clipped hedges',
    'Quayside planting', 'Géraniums et bouquet',
)

# Metres along the model's forward axis. Separate overlapping rows *before*
# lighting so, for instance, the entire forest behind the cooling towers is
# available when the camera peers around the nearer trees.
TREE_ROWS = {
    'azulejo': (-43., -31., -19., -12., -6., 0., 8., 18., 51., 71., 91.),
    'tuscany': (-46., -28., -11., 0., 15., 46., 74.),
    'vineyard': (-73., -64., -56., -48., -39., -31., -23., -16., -10., -5., 3.),
    'polder': (-34., -17., -5., 10., 27., 38., 50.), 'loch': (-6., 12.),
    'alpine': (-6., 7.), 'city': (-60., -40., -24., -11., 3., 18.), 'beacon': (15., 39.),
    'hydro': (-19., 7.), 'nuclear': (-25., 10.), 'coal': (-30., 6.),
    'gas': (-43., -37., -30., -21., -10., 22.), 'biogas': (10.,),
    'lisbon': (-84., -61., -50., -35., -16., 0., 10., 24.),
    'copenhagen': (-51., 32., 81., 147.), 'stockholm': (8., 15.),
    'amsterdam': (-61., -42., -19., 4., 19.),
    'berlin': (-83., -67., -51., -34., -17., 4., 10.),
    'prague': (-107., -94., -80., -64., -52., -29., -11., 4.),
    'rome': (-32., -21., -12., 4., 14.6, 18.7, 22.9, 27.),
    'paris': (120., 199., 245.), 'zurich': (-5.,),
    'edinburgh': (-22., -15., -10., -6., -2., 2., 6., 11., 20., 34.),
    'trondheim': (-90.0, -69.0, -51.0, -8.0, 12.0, 23.0, 33.0),
    'lund': (-52.0, -42.0, -32.0, -22.0, -12.0, -6.0, 0.0, 7.0, 14.0),
    'madrid': (-44.6, -27.0, -12.7, -5.3, 3.4, 11.86),
    'vienna': (-78.0, -55.0, -36.0, -18.0, -5.0, 6.0, 15.0),
    'hamburg': (-8.0, -2.0, 2.3, 7.0, 17.0, 28.0),
    'warsaw': (-60., -50., -40., -32., -23., -15., -9., -3., 7., 16., 28.),
    'barcelona': (-61., -50., -39., -31., -23., -17., -11., -6., -.5, 6., 13., 20., 30.),
    'bucharest': (-82.0, -62.0, -46.0, -34.0, -22.0, -10.0, -3.0, 6.0, 14.0, 25.0),
    'belgrade': (-75., -50., -34., -22., -12., -4., 5., 15., 26., 36.),
    'budapest': (-91.0, -77.0, -68.0, -60.0, -51.0, -43.0, -27.0, -11.0, -4.0, 3.0, 11.0, 20.0, 27.0),
    'munich': (-56.0, -38.0, -19.4, -9.7, 3.8, 20.5),
    'milan': (-76.0, -61.0, -48.0, -36.0, -22.0, -10.0, 0.0, 8.0, 15.0, 22.0),
    'sofia': (-86.0, -62.0, -44.0, -33.0, -24.0, -17.0, -10.0, -1.0, 9.0, 17.0, 25.0, 35.0),
    'cologne': (-85.0, -77.0, -68.0, -57.0, -48.0, -38.0, -18.0, -10.0, -4.0, 3.0, 11.0, 20.0, 29.0),
    'naples': (-46.0, -27.0, -11.0, 2.0, 13.0),
    'marseille': (-94.0, -76.0, -54.0, -15.0, -3.0, 3.0, 8.0, 12.0, 16.0, 22.0),
    'turin': (-95.0, -74.0, -58.0, -46.0, -36.0, -28.0, -20.0, -12.0, -4.0, 3.0, 11.0, 20.0, 28.0),
    'valencia': (-91.0, -82.0, -73.0, -63.0, -54.0, -46.0, -38.0, -31.0, -25.0, -17.0, -9.0, 2.0, 12.0, 18.0, 25.0, 35.0),
    'krakow': (-46.0, -27.0, -15.0, -5.0, 5.0, 13.0),
    'zagreb': (-63.0, -53.0, -45.0, -39.0, -33.0, -27.0, -19.0, -10.0, 3.0, 11.0, 22.0, 32.0),
    'frankfurt': (-102., -86., -72., -60., -50., -43., -35., -24., 7., 15., 23.),
    'zaragoza': (-103.0, -95.0, -87.0, -79.0, -71.0, -65.0, -59.0, -54.0, -49.0, -45.0, -41.0, -35.0, -28.0, -18.0, -9.0, -3.0, 2.0, 7.0, 14.0, 21.0, 29.0, 36.0),
    'seville': (-104.0, -92.0, -81.0, -72.0, -63.0, -54.0, -45.0, -36.0, -27.0, -19.0, -11.0, -5.0, 1.0, 9.0, 18.0, 26.0),
    'helsinki': (-13.8, -4.1, 4.2, 10.7),
    'rotterdam': (-92.0, -78.0, -66.0, -55.0, -46.0, -40.0, -34.0, -27.0, -22.0, -14.0, -7.0, -1.0, 5.0, 11.0, 16.0, 23.0),
    'wroclaw': (-90.0, -82.0, -74.0, -66.0, -59.0, -52.0, -45.0, -38.0, -31.0, -25.0, -19.0, -14.0, -10.0, -6.0, -2.0, 3.0, 9.0, 16.0, 24.0, 34.0),
    'athens': (-114.0, -105.0, -96.0, -87.0, -78.0, -69.0, -60.0, -51.0, -42.0, -33.0, -25.0, -18.0, -13.0, -8.0, -3.0, 3.0, 8.0, 14.0, 21.0),
    'lodz': (-31.0, -18.0, -8.0, -0.5),
    'palermo': (-87.0, -81.0, -74.0, -68.0, -61.0, -55.0, -49.0, -43.0, -37.0, -31.0, -27.0, -23.0, -19.0, -15.0, -11.0, -8.0, -5.0, -2.0, 1.0, 5.0, 9.0, 13.0, 19.0, 26.0, 33.0),
    'dusseldorf': (-101.0, -87.0, -73.0, -61.0, -50.0, -39.0, -28.0, -17.0, -9.0, -3.0, 4.0, 11.0, 19.0, 31.0),
    'vilnius': (-124.0, -114.0, -104.0, -94.0, -84.0, -74.0, -65.0, -56.0, -47.0, -38.0, -30.0, -23.0, -17.0, -10.0, -4.0, 2.0, 8.0, 15.0, 22.0, 31.0),
    'gothenburg': (-56.0, -44.0, -27.0, -16.0, -8.0, 0.0),
    'stuttgart': (-94.0, -87.0, -80.0, -73.0, -66.0, -59.0, -52.0, -45.0, -39.0, -33.0, -27.0, -21.0, -16.0, -12.0, -8.0, -4.0, 0.0, 5.0, 10.0, 16.0, 22.0, 28.0, 34.0, 39.0),
    'leipzig': (-121.0, -108.0, -96.0, -84.0, -73.0, -62.0, -51.0, -42.0, -34.0, -27.0, -21.0, -15.0, -10.0, -5.0, 2.0, 9.0, 17.0),
    'malaga': (-39.0, -25.0, -14.0, -6.0, 3.0, 8.0),
    'dortmund': (-85.0, -76.0, -67.0, -58.0, -49.0, -41.0, -33.0, -26.0, -21.0, -16.0, -10.0, -4.0, 3.0, 10.0, 17.0, 24.0, 32.0, 42.0),
    'riga': (-78.0, -66.0, -54.0, -42.0, -36.0, -30.0, -24.0, -19.0, -14.0, -10.0, -6.0, -3.0, 1.0, 5.0, 9.0, 13.0, 18.0, 24.0, 30.0, 37.0),
    'bremen': (-114., -99., -89., -76., -66., -58., -48., -39., -30., -21., -13., -6., 1., 9.),
    'essen': (-52.0, -40.0, -30.0, -17.8, -9.5, 2.0),
    'antwerp': (-76.0, -66.0, -56.0, -46.0, -37.0, -29.0, -22.0, -16.0, -10.0, -6.0, 0.0, 7.0, 15.0, 26.0, 35.0),
    'hague': (-98.0, -85.0, -73.0, -62.0, -51.0, -43.0, -34.0, -25.0, -16.0, -10.0, -3.0, 4.0, 11.0, 19.0),
    'genoa': (-13.1, -9.6, -6.4, -3.1, -0.8, 2.3, 5.7, 8.5, 11.7, 14.3),
    'dresden': (-86.0, -76.0, -67.0, -60.0, -55.0, -47.0, 0.63, 2.77, 6.7),
    'poznan': (-88.0, -77.0, -65.0, -54.0, -44.0, -33.0, -24.0, -17.0, -10.0, -3.0, 6.0, 13.0, 21.0, 28.0, 37.0),
    'nuremberg': (-102.0, -89.0, -78.0, -65.0, -56.0, -45.0, -36.0, -28.0, -21.0, -14.0, -8.0, -2.0, 5.0, 10.0, 17.0, 23.0, 30.0),
    'lyon': (-125.0, -111.0, -99.0, -88.0, -78.0, -69.0, -61.0, -53.0, -46.0, -39.0, -32.0, -26.0, -20.0, -14.0, -8.0, -3.0, 2.0, 7.0, 12.0, 17.0, 24.0, 31.0),
    'toulouse': (-74.0, -68.0, -61.0, -55.0, -47.0, -33.0, -17.0, -0.7, 5.76),
    'hanover': (-109.0, -99.0, -89.0, -77.0, -64.0, -51.0, -38.0, -27.0, -18.0, -10.0, -6.0, -1.0, 6.0, 14.0, 23.0),
    'duisburg': (-43.0, -36.0, -30.0, -24.0, -18.0, -12.0, -6.0, 3.0, 14.0, 23.0, 34.0, 44.0, 54.0, 79.0, 86.0, 91.0),
    'gdansk': (-111.0, -98.0, -88.0, -79.0, -71.0, -64.0, -57.0, -50.0, -44.0, -39.0, -34.0, -29.0, -23.0, -17.0, -11.0, -6.0, -2.0, 3.0, 8.0, 14.0, 23.0, 33.0),
    'murcia': (-67.0, -57.0, -50.0, -42.0, -34.0, -28.0, -21.0, -14.0, -7.0, 2.0, 10.0),
    'bratislava': (-111.0, -99.0, -88.0, -74.0, -64.0, -55.0, -48.0, -31.0, -14.0, -8.0, -3.0, 2.0, 11.0),
    'tallinn': (-96.0, -81.0, -69.0, -55.0, -48.6, -36.0, -29.0, -22.0, -16.0, -11.0, -6.0, -2.0, 4.0, 9.0, 15.0, 21.0, 27.0),
    # Keep separate rows either side of the palace. Farther away, the
    # curved supports can follow several ranks on the same wooded slope.
    'sintra': (-94., -81., -68., -57., -47., -38., -30., -24., -17., -10., -4., 4., 12., 22., 32.),
    'palma': (-33.0, -29.0, -24.0, -19.0, -14.0, -9.0, -4.0, 1.0, 8.0, 16.0),
    'brno': (-93.0, -81.0, -67.0, -56.0, -47.0, -39.0, -34.0, -27.0, -21.0, -16.0, -10.0, -6.0, -3.0, 2.0, 8.0, 15.0, 23.0, 29.0, 36.0),
    'bologna': (-47.0, -17.0, -3.0, 5.0),
    'szczecin': (-106.0, -96.0, -87.0, -78.0, -70.0, -62.0, -7.0, -3.0, 1.0, 5.0, 9.0, 13.0, 17.0, 21.0, 26.0, 31.0, 36.0, 41.0),
    'utrecht': (-78.0, -61.0, -46.0, -34.0, -24.0, -15.0, -6.5, -0.8, 5.5, 11.0, 18.5),
    'aarhus': (-106.0, -94.0, -83.0, -73.0, -65.0, -56.0, -47.0, -40.0, -34.0, -28.0, -22.0, -16.0, -10.0, -6.0, -2.0, 3.0, 8.0, 14.0, 21.0, 32.0),
    'alicante': (-7.0, 1.0, 5.0, 9.0, 13.0, 17.5, 21.0),
    'malmo': (-103.0, -91.0, -79.0, -68.0, -57.0, -47.0, -39.0, -30.0, -22.0, -16.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0, 21.0, 26.0),
    'florence': (-62.0, -47.0, -34.0, -25.0, -17.0, -9.0, -2.0, 7.0, 16.0),
    'novisad': (-78.0, -52.0, -36.0, -24.0, -18.0, -13.0, -8.0, -4.0, 2.0, 7.0, 14.0, 23.0, 37.0),
    'bochum': (-91.0, -80.0, -70.0, -61.0, -52.0, -44.0, -37.0, -30.0, -24.0, -18.0, -12.0, -6.0, 0.0, 6.0, 12.0, 18.0, 24.0, 31.0, 39.0),
    'nice': (-42.0, -31.0, -24.0, -17.0, -11.0, -7.0, -3.0, 1.0, 5.0, 9.0, 14.0, 20.0, 27.0, 36.0),
    'wuppertal': (-61.0, -52.0, -39.0, -29.0, -20.0, -12.0, -4.0, 5.0, 14.0, 22.0, 31.0),
    'bilbao': (-69.0, -49.0, -37.0, -28.0, -21.0, -14.0, -8.0, -2.0, 4.0, 9.0, 14.0, 21.0, 33.0, 49.0),
    'plovdiv': (-56.0, -49.0, -42.0, -36.0, -31.0, -26.0, -22.0, -18.0, -14.0, -10.0, -6.0, -2.0, 2.0, 6.0, 10.0, 14.0, 18.0, 22.0, 26.0, 30.0, 35.0),
    'nantes': (-63.0, -51.0, -40.0, -33.0, -28.0, -24.0, -19.0, -14.0, -10.0, -5.0, 0.0, 6.0, 12.0, 18.0, 25.0, 32.0),
    'bielefeld': (-101.0, -90.0, -79.0, -68.0, -57.0, -46.0, -35.0, -25.0, -15.0, -6.0, 4.0, 15.0, 26.0),
    'varna': (-62.0, -51.0, -43.0, -34.0, -27.0, -20.0, -15.0, -10.0, -6.0, -2.0, 4.0, 9.0, 15.0, 21.0, 29.0, 41.0, 53.0, 71.0),
    'espoo': (-81.0, -70.0, -61.0, -53.0, -45.0, -38.0, -32.0, -27.0, -22.0, -17.0, -12.0, -7.0, -2.0, 3.0, 8.0, 13.0, 18.0, 23.0, 30.0, 43.0, 56.0, 68.0, 81.0),
    'lublin': (-96.0, -81.0, -68.0, -55.0, -43.0, -35.0, -28.0, -22.0, -16.0, -11.0, -7.0, -3.0, 0.0, 5.0, 10.0, 15.0, 21.0, 26.0),
    'cordoba': (-85.1, -75.8, -65.9, -52.1, -37.5, -27.0, -18.0, -6.0, 7.1, 19.1),
    'gaia': (-37.0, -31.0, -25.0, -20.0, -16.0, -12.0, -8.0, -4.0, 0.0, 4.0, 8.0, 12.0, 16.0, 21.0, 27.0, 34.0, 42.0, 51.0, 62.0),
    'bydgoszcz': (-95.0, -83.0, -73.0, -64.0, -54.0, -46.0, -38.0, -32.0, -26.0, -19.0, -12.0, -7.0, -3.0, 0.0, 4.0, 9.0, 15.0, 21.0, 26.0),
    'montpellier': (-112.0, -98.0, -85.0, -74.0, -64.0, -56.0, -49.0, -42.0, -36.0, -30.0, -25.0, -20.0, -15.0, -10.0, -5.0, 0.0, 5.0, 10.0, 15.0, 21.0, 28.0, 36.0, 44.0, 53.0),
}


def group_crowns(depth, spans, forward):
    """Keep each tree on one side of a row cut, even with a wide crown."""
    previous = 0
    for i in range(0, len(spans), 5):
        first, stop, x, y, z = spans[i:i+5]
        first, stop = int(first), int(stop)
        if not previous <= first < stop <= len(depth):
            raise ValueError('Crown no longer matches the original face order')
        depth[first:stop] = forward[0]*x + forward[1]*y + forward[2]*z + forward[3]
        previous = stop


def family(layer):
    return layer.partition('_')[0]


def layer(site, obj):
    name = re.sub(r'\.\d{3,}$', '', obj.name)
    material = obj.data.materials[0].name if obj.data.materials else ''
    if obj.get('actor') or obj.get('swell'):
        return 'architecture'
    if name == 'Rotor blade':
        return 'rotors'
    if site == 'loch' and name == 'Valley • loch 0':
        # The near headland intersects the lake and must occlude the water.
        return 'land'
    if name in NEAR_RIDGES.get(site, ()):
        # ridge() draws the terrain grid and triangulated trees separately.
        return 'land' if len(obj.data.polygons[0].vertices) == 4 else 'leaves'
    if site=='hydrogen' and name.startswith('Sierra'):
        # These two low headlands meet the strait in front of the
        # horizon. A backdrop lets the sea cut through their slopes.
        return 'land'
    if name.startswith(DISTANT) or material.startswith('Range '):
        return 'sky'
    # Bake subpixel busbars and mullions directly on the module faces.
    # These sit in front of the other meshes at grazing angles and need
    # the sky reflection from the actual installation, not a normal ray.
    # Include the narrow silver perimeter too. Its centre is hidden
    # under the cells, leaving only a thin visible rim.
    if material in {'PV cells', 'Remote cells'} or name == 'Roof module frame':
        return 'panels'
    if name == 'Panel mullions' or (site, material) in {('city','6884ad'), ('alpine','93aed1')}:
        return 'wiring'
    if material in {'Fjord', 'Seine', 'Tagus', 'Whitewater'}:
        return 'water'
    if site == 'hydro' and material in ('Spillway', 'Foam'):
        return 'rapids'
    if name.startswith(('Wind • geothermal', 'Wind • Coal plume', 'Wind • Water vapour')):
        return 'steam'
    if site == 'lisbon' and name.startswith(('Calçada portuguesa','Largo • travessa')):
        # The graded mortar below follows every bend and crest. The
        # individual chamfers in the limestone belong in its radiance map.
        return 'cover'
    if site=='plovdiv' and name in ('Orchestra • foundation','Cavea • Diazoma',
                                    'Cavea • I','Cavea • II','Cavea • Belvedere'):
        # Keep the actual terraced geometry. Project the seating and decks
        # together so the narrow joints share the lighting of their neighbours.
        return 'land'
    if site=='barcelona':
        # Keep the beach under the breakwaters as the view tilts. The
        # pier lights and sailboats use their own geometry and depth.
        if name in ('Mediterranean','Sea glints'):
            return 'water'
        if name=='Barceloneta beach':
            return 'land'
    if site=='oslo':
        # Capture the folded marble and joints at the same scale on
        # either side of each crease, including the oblique quay wall.
        if name in ('Marble field', 'West terraces', 'East return', 'East slope',
                    'Return slope', 'East canopy', 'Low wing', 'Studio roof',
                    'Promenade', 'Quay blocks', 'Opera quay'):
            return 'land'
        if name=='Paving stones':
            return 'cover'
    if site=='varna':
        if name in ('Вл. Варненчик','Тротоар','Градина • алеи','Улица','Алея'):
            return 'land'
        if name in ('Плочник','Маркировка','Боя','Пешеходна пътека'):
            return 'cover'
    if name in ROCKS.get(site, ()):
        return 'land'
    if site=='novisad' and name in ('Paradni plato', 'Kej • ulica', 'Varadin • prilaz',
                                    'Varadin • obala', 'Žeželj • nasip'):
        return 'land'
    if site=='rotterdam' and name=='Boompjes • walk':
        return 'land'
    if site=='bucharest' and name=='Parterres • clipped box':
        # Keep the low hedge profiles with the roses on their beds.
        return 'land'
    if site=='hanover' and name=='Maschpark • Wurzelstöcke':
        return 'land'
    if site=='antwerp' and name in ('Astridplein • voetpaden','Plantsoen • wandelpaden','Stad • rijbanen'):
        # Travellers, wheelsets and trees meet these raised pavements.
        return 'land'
    if site=='lublin' and name=='Królewska • chodnik':
        return 'land'
    if name == 'Orchards' and site=='stockholm':
        return 'land'
    if site=='gas':
        if name=='Olive bark':
            # Keep the forked branches with their own olives and pines.
            return 'leaves'
        if name in ('Paving','Access road'):
            # The apron is one continuous slab over fifty metres wide.
            # Give it the same texture scale as the approach road.
            return 'land'
        if name=='Centre stripe':
            return 'cover'
    if site=='city':
        # Carry the path texture round the bends. The little quads of
        # gravel would otherwise read as individual bands of solid colour.
        if name in ('Footpath to crossing','Cycleway','Stone edging','Raised crossing',
                    'Footway slab','Kerb return','Corner flagstone'):
            return 'land'
        if name in ('Divider','Inset gutter','Gravel edging'):
            return 'cover'
    if site=='vienna' and name=='Clipped box':
        # Bake the rose beds and their low, curved box borders together.
        # The hedges keep their 3D profile for the moving camera.
        return 'land'
    if site=='berlin':
        # Map the flags onto the long banks for continuous shadows under
        # the trees. The edging, wall and capping stones keep their relief.
        if name=='Wharf' or material=='Museum lawns':
            return 'land'
        if name=='Quay • paving':
            return 'cover'
    if site=='zurich' and name in ('Rathausquai','Stadthausquai','Grossmünster terrace',
                                   'Abbey square'):
        # Map the setts continuously along the promenade. The projecting
        # stones on the vertical quay walls keep their own surface charts.
        return 'land'
    if name.startswith(CROWNS) or (name=='Bark' and site in TREE_ROWS):
        return 'leaves'
    if name.startswith(FLOWERS) or name.endswith(('• geraniums','• flower boxes')):
        return 'flowers'
    if name.startswith(COVER):
        return 'cover'
    if name in LAND:
        return 'land'
    if site=='zagreb' and name=='Grbovi • višebojni crijep':
        # The glazed tiles sit on a single pitched plane. Filter the
        # coats of arms as continuous inlay, like the inclined setts.
        return 'paving'
    if name == 'Nyhavn • hand-laid setts':
        return 'paving'
    if name.startswith(('Coursed granite setts', 'Curb and paving flags', 'Quay • paving',
                        'Paving and setts', 'Flagstones • Wet', 'Flagstones • Rain')):
        return 'paving'
    return 'architecture'

