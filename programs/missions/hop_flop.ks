runOncePath("programs/models/starship/Hop").  // #include "../models/starship/Hop.ks"

// Taller hop that inserts the belly-flop before landing (see Hop target > 1000).
global MISSION_CONFIG is lexicon(
    "name", "hop_flop",
    "maneuvers", queue(
        Hop(2000)
    )
).
