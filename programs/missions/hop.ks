runOncePath("programs/models/starship/Hop").  // #include "../models/starship/Hop.ks"

global MISSION_CONFIG is lexicon(
    "name", "hop",
    "maneuvers", queue(
        Hop(800)
    )
).
