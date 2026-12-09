"""ELDOR merged 14-class taxonomy (canonical IDs from IRSC/ELDOR README)."""

CLASS_ID_TO_NAME = {
    0: "Background",
    1: "Building",
    2: "Mining raft",
    3: "Primary Forest",
    4: "Heavy machinery",
    5: "Water bodies",
    6: "Agricultural crop",
    7: "Compact mounds",
    8: "Gravel mounds",
    9: "Grass",
    10: "Type 1 natural regeneration",
    11: "Type 2 natural regeneration",
    12: "Bare ground",
    13: "Sluice",
    14: "Vehicles",
}

# Extremely rare / enforcement-critical small targets
RARE_CLASS_IDS = {1, 2, 4, 13, 14}  # Building, Mining raft, Heavy machinery, Sluice, Vehicles

# Disturbance / non-forest cover used for indicators (objective facts only)
DISTURBANCE_CLASS_IDS = {1, 2, 4, 6, 7, 8, 9, 12, 13, 14}

FOREST_ID = 3
WATER_ID = 5
BACKGROUND_ID = 0

# Pure-forest gate for Path-1 early stop labels (objective, not risk_level)
PURE_FOREST_MIN_RATIO = 0.95
