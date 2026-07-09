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
}

# Default ship classes selected on first launch
DEFAULT_SHIP_CLASSES = ["T1 Frigate", "T1 Destroyer", "T1 Cruiser"]

# Ship purposes: group_id → purpose string
# This mapping is based on ESI group names and combat roles
GROUP_PURPOSE_MAP = {
    25: "Combat",      # Frigate
    420: "Combat",     # Destroyer
    26: "Combat",      # Cruiser
    27: "Combat",      # Battleship
    419: "Combat",     # Combat Battlecruiser
    324: "Combat",     # Assault Frigate
    358: "Combat",     # Heavy Assault Cruiser
    831: "Tackle",     # Interceptor
    830: "EWAR",       # Covert Ops
    833: "EWAR",       # Force Recon Ship
    894: "EWAR",       # Heavy Interdiction Cruiser
    832: "Logistics",  # Logistics
    963: "Combat",     # Strategic Cruiser
    1305: "Combat",    # Tactical Destroyer
    1201: "Combat",    # Attack Battlecruiser
    900: "Combat",     # Marauder
    898: "Combat",     # Black Ops
}

# Excluded group IDs (capitals, industrials, etc. - never include these)
# Based on actual ESI group IDs from /universe/categories/6/
EXCLUDED_GROUP_IDS = {
    28,     # Hauler
    29,     # Capsule
    30,     # Titan
    31,     # Shuttle
    237,    # Corvette
    380,    # Deep Space Transport
    381,    # Elite Battleship (empty group)
    463,    # Mining Barge
    485,    # Dreadnought
    513,    # Freighter
    541,    # Interdictor
    543,    # Carrier
    547,    # Carrier
    659,    # Supercarrier
    883,    # Capital Industrial Ship
    902,    # Jump Freighter
    941,    # Industrial Command Ship
    1022,   # Prototype Exploration Ship
    1202,   # Blockade Runner
    1283,   # Expedition Frigate
    1538,   # Force Auxiliary
    1972,   # Flag Cruiser
    2001,   # Citizen Ships
    4594,   # Lancer Dreadnought
    4902,   # Expedition Command Ship
    5087,   # Special Edition Yachts
    5120,   # Command Carrier
}

# Ships to always exclude from randomization regardless of filters
# (novelty/event ships, yachts, etc. that have no real PvP use)
EXCLUDED_SHIP_NAMES = {
    "Opux Luxury Yacht",
    "Victorieux Luxury Yacht",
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
