runOncePath("programs/helpers/ConfigureStarshipFlaps").  // #include "../../helpers/ConfigureStarshipFlaps.ks"
runOncePath("programs/helpers/GetThrustForStage").  // #include "../../helpers/GetThrustForStage.ks"

function Flop {

    // Hold near hover thrust so the flip does not become a freefall.
    local g_force is ship:body:mu / (ship:body:radius + ship:altitude) ^ 2.
    local maximum_vertical_acceleration is getThrustForStage() / max(0.1, ship:mass).
    local throttle_to is 0.
    if maximum_vertical_acceleration > 0 {
        set throttle_to to min(0.6, g_force / maximum_vertical_acceleration).
    }

    // Belly-flop attitude: pitched over toward the horizon, engines trailing.
    local steer_to is up + r(-70, 0, 180).
    local flaps_configured is false.
    local flop_started_at is 0.

    function isComplete {
        if flop_started_at = 0 {
            return false.
        }
        local height_above_ground is ship:altitude - ship:geoPosition:terrainHeight.
        // Hand off early if we are already in the landing corridor.
        if height_above_ground < 500 {
            return true.
        }
        // Prefer completing on a real belly-flop attitude. Allow enough hold
        // time for limited-rate attitude dynamics (~30 deg/s) to reach ~55°.
        if vang(ship:facing:vector, ship:up:vector) > 55 {
            return true.
        }
        return time:seconds - flop_started_at > 4.
    }

    function update {
        if flop_started_at = 0 {
            set flop_started_at to time:seconds.
        }
        if not flaps_configured {
            set flaps_configured to configureStarshipFlaps(90, 0).
            // If the craft has no hinges (sim / early craft), do not retry every tick.
            if not flaps_configured {
                set flaps_configured to true.
            }
        }
    }

    function getDirection {
        return steer_to.
    }

    function getThrottle {
        return throttle_to.
    }

    function getName {
        return "Flop".
    }

    return lexicon(
        "isComplete", isComplete@,
        "update", update@,
        "getDirection", getDirection@,
        "getThrottle", getThrottle@,
        "getName", getName@
    ).
}
