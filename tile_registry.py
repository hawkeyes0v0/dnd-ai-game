#!/usr/bin/env python3
"""
Terrain Tile Registry for the AI D&D world map.

Maps canonical D&D terrain/feature keywords to emoji tiles. Used by the
backend to classify generated scenes and by the GUI to render map tiles.
"""

# Canonical terrain tiles: terrain key -> {icon, label, keywords}
TERRAIN_TILES = {
    'plains':        {'icon': '🌾', 'label': 'Plains'},
    'forest':        {'icon': '🌲', 'label': 'Forest'},
    'dark_forest':   {'icon': '🌑', 'label': 'Dark Forest'},
    'mountains':     {'icon': '⛰️', 'label': 'Mountains'},
    'hills':         {'icon': '🏔️', 'label': 'Hills'},
    'desert':        {'icon': '🏜️', 'label': 'Desert'},
    'swamp':         {'icon': '🐸', 'label': 'Swamp'},
    'coast':         {'icon': '🏖️', 'label': 'Coast'},
    'ocean':         {'icon': '🌊', 'label': 'Ocean'},
    'river':         {'icon': '🛶', 'label': 'River'},
    'lake':          {'icon': '🦢', 'label': 'Lake'},
    'tundra':        {'icon': '🧊', 'label': 'Tundra'},
    'jungle':        {'icon': '🌴', 'label': 'Jungle'},
    'cave':          {'icon': '🕳️', 'label': 'Cave'},
    'volcano':       {'icon': '🌋', 'label': 'Volcano'},
    'ruins':         {'icon': '🏛️', 'label': 'Ruins'},
    'castle':        {'icon': '🏰', 'label': 'Castle'},
    'city':          {'icon': '🏙️', 'label': 'City'},
    'village':       {'icon': '🏘️', 'label': 'Village'},
    'town':          {'icon': '🏘️', 'label': 'Town'},
    'dungeon':       {'icon': '⛓️', 'label': 'Dungeon'},
    'temple':        {'icon': '🛕', 'label': 'Temple'},
    'tower':         {'icon': '🗼', 'label': 'Tower'},
    'bridge':        {'icon': '🌉', 'label': 'Bridge'},
    'keep':          {'icon': '🏯', 'label': 'Keep'},
    'mine':          {'icon': '⛏️', 'label': 'Mine'},
    'port':          {'icon': '⚓', 'label': 'Port'},
    'farm':          {'icon': '🚜', 'label': 'Farm'},
    'graveyard':     {'icon': '🪦', 'label': 'Graveyard'},
    'inn':           {'icon': '🍺', 'label': 'Inn'},
    'market':        {'icon': '🏪', 'label': 'Market'},
    'campsite':      {'icon': '🏕️', 'label': 'Campsite'},
    'oasis':         {'icon': '🌴', 'label': 'Oasis'},
    'glacier':       {'icon': '🏔️', 'label': 'Glacier'},
    'badlands':      {'icon': '🟥', 'label': 'Badlands'},
    'crystal_cave':  {'icon': '💎', 'label': 'Crystal Cave'},
}

# Keyword -> terrain key (first match wins; checked in order below)
KEYWORD_MAP = [
    ('dark forest', 'dark_forest'), ('enchanted forest', 'forest'), ('wood', 'forest'),
    ('tree', 'forest'), ('forest', 'forest'),
    ('mountain', 'mountains'), ('peak', 'mountains'), ('alpine', 'mountains'),
    ('hill', 'hills'), ('barrow', 'hills'),
    ('desert', 'desert'), ('dune', 'desert'), ('sand', 'desert'), ('waste', 'badlands'),
    ('badlands', 'badlands'), ('canyon', 'badlands'),
    ('swamp', 'swamp'), ('marsh', 'swamp'), ('bog', 'swamp'), ('mire', 'swamp'),
    ('coast', 'coast'), ('beach', 'coast'), ('shore', 'coast'),
    ('ocean', 'ocean'), ('sea', 'ocean'),
    ('river', 'river'), ('stream', 'river'), ('ford', 'river'),
    ('lake', 'lake'), ('pool', 'lake'),
    ('tundra', 'tundra'), ('ice', 'tundra'), ('snow', 'tundra'), ('frost', 'tundra'),
    ('jungle', 'jungle'),
    ('crystal', 'crystal_cave'), ('geode', 'crystal_cave'),
    ('cave', 'cave'), ('cavern', 'cave'), ('grotto', 'cave'), ('tunnel', 'cave'),
    ('volcano', 'volcano'), ('lava', 'volcano'),
    ('ruin', 'ruins'), ('temple', 'temple'), ('shrine', 'temple'),
    ('castle', 'castle'), ('fortress', 'castle'), ('citadel', 'castle'), ('keep', 'keep'),
    ('city', 'city'), ('metropolis', 'city'),
    ('town', 'town'), ('village', 'village'), ('hamlet', 'village'), ('settlement', 'village'),
    ('dungeon', 'dungeon'), ('prison', 'dungeon'), ('crypt', 'dungeon'),
    ('tower', 'tower'), ('spire', 'tower'), ('lighthouse', 'tower'),
    ('bridge', 'bridge'),
    ('mine', 'mine'), ('quarry', 'mine'),
    ('port', 'port'), ('harbor', 'port'), ('dock', 'port'),
    ('farm', 'farm'), ('field', 'farm'), ('grain', 'farm'),
    ('graveyard', 'graveyard'), ('cemetery', 'graveyard'), ('tomb', 'graveyard'),
    ('inn', 'inn'), ('tavern', 'inn'),
    ('market', 'market'), ('bazaar', 'market'),
    ('camp', 'campsite'),
    ('oasis', 'oasis'),
    ('plains', 'plains'), ('steppe', 'plains'), ('grassland', 'plains'),
]


UNDERGROUND_TERRAINS = {'cave', 'crystal_cave', 'dungeon', 'mine'}


def is_underground_terrain(terrain):
    """True if this terrain belongs to the below-ground map layer."""
    return (terrain or '').lower() in UNDERGROUND_TERRAINS


def classify_terrain(text):
    """Return the terrain key for a free-text scene description.

    Falls back to 'plains' when no keyword matches.
    """
    text = (text or '').lower()
    for keyword, terrain in KEYWORD_MAP:
        if keyword in text:
            return terrain
    return 'plains'


def tile_for_terrain(terrain):
    """Return {'icon', 'label', 'terrain'} for a terrain key."""
    key = (terrain or '').lower().replace(' ', '_')
    entry = TERRAIN_TILES.get(key, TERRAIN_TILES['plains'])
    return {'terrain': key, 'icon': entry['icon'], 'label': entry['label']}
