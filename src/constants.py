"""
EVE Online ship data constants and mappings.

This module contains all static EVE-specific knowledge:
- Ship class mappings (T1, T2, faction, etc.)
- Race IDs and names
- Ship purposes (Combat, EWAR, Logistics, etc.)
- Dogma attribute IDs for slot/drone data
- Excluded group IDs (capitals, industrials, etc.)
"""

# Dogma attribute IDs for extracting ship stats
DOGMA_ATTR_IDS = {
    "high_slots": 14,
    "mid_slots": 13,
    "low_slots": 12,
    "rig_slots": 1137,
    "drone_bandwidth": 1271,
    "drone_capacity": 283,
}

# Race ID to name mapping
RACES = {
    1: "Caldari",
    2: "Minmatar",
    4: "Amarr",
    8: "Gallente",
}

# Shared meta group list for classes that should be allowed across all tech tiers.
ALL_META_GROUPS = [1, 2, 3, 4, 14]

# Ship class definitions: UI label → {group_ids, meta_group_ids}
# Group IDs from ESI /universe/categories/6/ endpoint
# Meta groups: 1=T1, 2=T2, 3=Storyline, 4=Faction/Navy, 14=T3
SHIP_CLASS_LABELS = {
    # T1 core combat line
    "T1 Frigate": {
        "group_ids": [25],  # Frigate
        "meta_groups": [1],
    },
    "T1 Destroyer": {
        "group_ids": [420],  # Destroyer
        "meta_groups": [1],
    },
    "T1 Cruiser": {
        "group_ids": [26],  # Cruiser
        "meta_groups": [1],
    },
    "T1 Battlecruiser": {
        "group_ids": [419],  # Combat Battlecruiser
        "meta_groups": [1],
    },
    "T1 Battleship": {
        "group_ids": [27],  # Battleship
        "meta_groups": [1],
    },
    # T2 core combat line
    "T2 Frigate": {
        "group_ids": [25],  # Frigate
        "meta_groups": [2],
    },
    "T2 Destroyer": {
        "group_ids": [420],  # Destroyer
        "meta_groups": [2],
    },
    "T2 Cruiser": {
        "group_ids": [26],  # Cruiser
        "meta_groups": [2],
    },
    "T2 Battlecruiser": {
        "group_ids": [419],  # Combat Battlecruiser
        "meta_groups": [2],
    },
    "T2 Battleship": {
        "group_ids": [27],  # Battleship
        "meta_groups": [2],
    },
    # Navy/Faction line
    "Navy Frigate": {
        "group_ids": [25],  # Frigate
        "meta_groups": [4],
    },
    "Navy Destroyer": {
        "group_ids": [420],  # Destroyer
        "meta_groups": [4],
    },
    "Navy Cruiser": {
        "group_ids": [26],  # Cruiser
        "meta_groups": [4],
    },
    "Navy Battlecruiser": {
        "group_ids": [419],  # Combat Battlecruiser
        "meta_groups": [4],
    },
    "Navy Battleship": {
        "group_ids": [27],  # Battleship
        "meta_groups": [4],
    },
    # T3 line
    "T3 Cruiser": {
        "group_ids": [963],  # Strategic Cruiser
        "meta_groups": [14],
    },
    "T3 Destroyer": {
        "group_ids": [1305],  # Tactical Destroyer
        "meta_groups": [14],
    },
    # Specialist T2 subcategories (can appear at various tech levels)
    "Assault Frigate": {
        "group_ids": [324],
        "meta_groups": [1, 2, 3, 4],  # Accept all tech levels
    },
    "Interceptor": {
        "group_ids": [831],
        "meta_groups": [1, 2, 3, 4],
    },
    "Covert Ops": {
        "group_ids": [830],
        "meta_groups": [1, 2, 3, 4],
    },
    "Recon": {
        "group_ids": [833],  # Force Recon Ship
        "meta_groups": [1, 2, 3, 4],
    },
    "Heavy Assault Cruiser": {
        "group_ids": [358],
        "meta_groups": [1, 2, 3, 4],
    },
    "Heavy Interdiction Cruiser": {
        "group_ids": [894],
        "meta_groups": [1, 2, 3, 4],
    },
    "Logistics": {
        "group_ids": [832],
        "meta_groups": [1, 2, 3, 4],
    },
    "Strategic Cruiser": {
        "group_ids": [963],
        "meta_groups": [1, 2, 3, 4, 14],
    },
    # Specialty combat ships
    "Attack Battlecruiser": {
        "group_ids": [1201],
        "meta_groups": [1, 2, 3, 4],
    },
    "Marauder": {
        "group_ids": [900],
        "meta_groups": [1, 2, 3, 4],
    },
    "Black Ops": {
        "group_ids": [898],
        "meta_groups": [1, 2, 3, 4],
    },
    "Stealth Bomber": {
        "group_ids": [834],
        "meta_groups": [1, 2, 3, 4],
    },
    "Combat Recon Ship": {
        "group_ids": [906],
        "meta_groups": [1, 2, 3, 4],
    },
    "Tactical Destroyer": {
        "group_ids": [1305],
        "meta_groups": [1, 2, 3, 4, 14],
    },
    "Command Ship": {
        "group_ids": [540],
        "meta_groups": [1, 2, 3, 4],
    },
    "Command Destroyer": {
        "group_ids": [1534],
        "meta_groups": [1, 2, 3, 4],
    },
    "Electronic Attack Ship": {
        "group_ids": [893],
        "meta_groups": [1, 2, 3, 4],
    },
    "Logistics Frigate": {
        "group_ids": [1527],
        "meta_groups": [1, 2, 3, 4],
    },
    # Additional ship classes from the full EVE ship category.
    # These are kept available so they can be surfaced in the GUI if desired.
    "Corvette": {
        "group_ids": [237],
        "meta_groups": ALL_META_GROUPS,
    },
    "Hauler": {
        "group_ids": [28],
        "meta_groups": ALL_META_GROUPS,
    },
    "Capsule": {
        "group_ids": [29],
        "meta_groups": ALL_META_GROUPS,
    },
    "Shuttle": {
        "group_ids": [31],
        "meta_groups": ALL_META_GROUPS,
    },
    "Interdictor": {
        "group_ids": [541],
        "meta_groups": ALL_META_GROUPS,
    },
    "Mining Barge": {
        "group_ids": [463],
        "meta_groups": ALL_META_GROUPS,
    },
    "Exhumer": {
        "group_ids": [543],
        "meta_groups": ALL_META_GROUPS,
    },
    "Deep Space Transport": {
        "group_ids": [380],
        "meta_groups": ALL_META_GROUPS,
    },
    "Freighter": {
        "group_ids": [513],
        "meta_groups": ALL_META_GROUPS,
    },
    "Jump Freighter": {
        "group_ids": [902],
        "meta_groups": ALL_META_GROUPS,
    },
    "Blockade Runner": {
        "group_ids": [1202],
        "meta_groups": ALL_META_GROUPS,
    },
    "Industrial Command Ship": {
        "group_ids": [941],
        "meta_groups": ALL_META_GROUPS,
    },
    "Prototype Exploration Ship": {
        "group_ids": [1022],
        "meta_groups": ALL_META_GROUPS,
    },
    "Expedition Frigate": {
        "group_ids": [1283],
        "meta_groups": ALL_META_GROUPS,
    },
    "Expedition Command Ship": {
        "group_ids": [4902],
        "meta_groups": ALL_META_GROUPS,
    },
    "Titan": {
        "group_ids": [30],
        "meta_groups": ALL_META_GROUPS,
    },
    "Dreadnought": {
        "group_ids": [485],
        "meta_groups": ALL_META_GROUPS,
    },
    "Lancer Dreadnought": {
        "group_ids": [4594],
        "meta_groups": ALL_META_GROUPS,
    },
    "Carrier": {
        "group_ids": [547],
        "meta_groups": ALL_META_GROUPS,
    },
    "Supercarrier": {
        "group_ids": [659],
        "meta_groups": ALL_META_GROUPS,
    },
    "Force Auxiliary": {
        "group_ids": [1538],
        "meta_groups": ALL_META_GROUPS,
    },
    "Capital Industrial Ship": {
        "group_ids": [883],
        "meta_groups": ALL_META_GROUPS,
    },
    "Command Carrier": {
        "group_ids": [5120],
        "meta_groups": ALL_META_GROUPS,
    },
    "Flag Cruiser": {
        "group_ids": [1972],
        "meta_groups": ALL_META_GROUPS,
    },
    "Citizen Ships": {
        "group_ids": [2001],
        "meta_groups": ALL_META_GROUPS,
    },
}

# Default ship classes selected on first launch
DEFAULT_SHIP_CLASSES = ["T1 Frigate", "T1 Destroyer", "T1 Cruiser"]

# Ship purposes: group_id → purpose string
# This mapping is based on ESI group names and combat roles
GROUP_PURPOSE_MAP = {
    237: "Combat",    # Corvette
    25: "Combat",      # Frigate
    28: "Transport",   # Hauler
    30: "Combat",      # Titan
    31: "Transport",   # Shuttle
    420: "Combat",     # Destroyer
    26: "Combat",      # Cruiser
    27: "Combat",      # Battleship
    419: "Combat",     # Combat Battlecruiser
    324: "Combat",     # Assault Frigate
    358: "Combat",     # Heavy Assault Cruiser
    380: "Transport",  # Deep Space Transport
    463: "Mining",     # Mining Barge
    485: "Combat",     # Dreadnought
    513: "Transport",  # Freighter
    541: "Tackle",     # Interdictor
    543: "Mining",     # Exhumer
    547: "Combat",     # Carrier
    659: "Combat",     # Supercarrier
    883: "Transport",  # Capital Industrial Ship
    902: "Transport",  # Jump Freighter
    941: "Transport",  # Industrial Command Ship
    1022: "Exploration",# Prototype Exploration Ship
    1202: "Transport",  # Blockade Runner
    1283: "Exploration",# Expedition Frigate
    831: "Tackle",     # Interceptor
    830: "EWAR",       # Covert Ops
    833: "EWAR",       # Force Recon Ship
    894: "EWAR",       # Heavy Interdiction Cruiser
    832: "Logistics",  # Logistics
    963: "Combat",     # Strategic Cruiser
    1305: "Combat",    # Tactical Destroyer
    1201: "Combat",    # Attack Battlecruiser
    1538: "Logistics", # Force Auxiliary
    900: "Combat",     # Marauder
    898: "Combat",     # Black Ops
    4594: "Combat",    # Lancer Dreadnought
    4902: "Exploration",# Expedition Command Ship
    5120: "Combat",    # Command Carrier
    1972: "Combat",    # Flag Cruiser
}

# Hard group exclusions are intentionally left empty so ship classes can be
# surfaced in the GUI; special-case ships are excluded by name instead.
EXCLUDED_GROUP_IDS = set()

# Ships to always exclude from randomization regardless of filters
# (novelty/event ships, yachts, etc. that have no real PvP use)
EXCLUDED_SHIP_NAMES = {
    "Opux Luxury Yacht",
    "Victorieux Luxury Yacht",
    "Bestla",
    "Vangel",
    "Raven State Issue",
    "Tempest Tribal Issue",
    "Freki",
    "Mimir",
    "Utu",
    "Adrestia",
    "Malice",
    "Cambion",
    "Etana",
    "Chremoas",
    "Moracha",
    "Whiptail",
    "Chameleon",
    "Imp",
    "Fiend",
    "Caedes",
    "Rabisu",
    "Virtuoso",
    "Victor",
    "Hydra",
    "Tiamat",
    "Raiju",
    "Laelaps",
    "Geri",
    "Shapash",
    "Cybele",
    "Sidewinder",
    "Cobra",
    "Python",
    "Gold Magnate",
    "Silver Magnate",
    "Guardian-Vexor",
}

# Default settings
DEFAULT_SETTINGS = {
    "default_ship_classes": DEFAULT_SHIP_CLASSES,
    "default_races": [],
    "default_purposes": [],
    "cache_images": True,
    "image_size": 512,
    "image_server": "esi",  # "esi" or "evepc"
}
