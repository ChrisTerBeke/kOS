runOncePath("programs/helpers/CalculateUpDirection").  // #include "../../helpers/CalculateUpDirection.ks"
runOncePath("programs/helpers/ConfigureStarshipFlaps").  // #include "../../helpers/ConfigureStarshipFlaps.ks"
runOncePath("programs/helpers/GetThrustForStage").  // #include "../../helpers/GetThrustForStage.ks"

function Landing {

    // Soft-touch height above terrain that counts as landed.
    parameter touchdown_altitude is 5.

    local throttle_to is 0.
    local steer_to is calculateUpDirection().
    local flaps_configured is false.

    local landing_pad_latitude is ship:geoPosition:lat.
    local landing_pad_longitude is ship:geoPosition:lng.

    function isComplete {
        if ship:status = "LANDED" or ship:status = "SPLASHED" {
            return true.
        }
        local height_above_ground is ship:altitude - ship:geoPosition:terrainHeight.
        return height_above_ground <= touchdown_altitude and abs(ship:verticalspeed) < 2.
    }

    function update {
        if not flaps_configured {
            set flaps_configured to configureStarshipFlaps(0, 0).
            if not flaps_configured {
                set flaps_configured to true.
            }
        }

        local latitude_from_pad is landing_pad_latitude - ship:geoPosition:lat.
        local longitude_from_pad is landing_pad_longitude - ship:geoPosition:lng.
        set steer_to to calculateUpDirection() + r((-latitude_from_pad * 200), -longitude_from_pad * 400, 180).

        local height_above_ground is ship:altitude - ship:geoPosition:terrainHeight.
        local g_force is ship:body:mu / (ship:body:radius + ship:altitude) ^ 2.
        local maximum_vertical_acceleration is getThrustForStage() / ship:mass.
        if maximum_vertical_acceleration <= 0 {
            set throttle_to to 0.
            return.
        }

        local hover_throttle is g_force / maximum_vertical_acceleration.
        local net_accel is max(0.1, maximum_vertical_acceleration - g_force).
        local distance_to_pad is max(0.1, height_above_ground - touchdown_altitude).

        // Classic suicide-burn gate: ignite when remaining height is inside the
        // stopping distance for the current descent rate (plus a safety margin).
        local stopping_distance is 0.
        if ship:verticalspeed < 0 {
            set stopping_distance to (ship:verticalspeed * ship:verticalspeed) / (2 * net_accel).
        }

        if height_above_ground <= touchdown_altitude and abs(ship:verticalspeed) < 0.5 {
            set throttle_to to 0.
        } else if height_above_ground < 120 {
            // Final approach: track a gentle sink rate into the pad.
            local approach_rate is max(-12, 0 - distance_to_pad / 4).
            local rate_error is approach_rate - ship:verticalspeed.
            set throttle_to to max(0, min(1, hover_throttle + rate_error / maximum_vertical_acceleration)).
        } else if distance_to_pad <= stopping_distance * 1.2 + 20 and ship:verticalspeed < -2 {
            // High-altitude suicide burn into the stopping envelope.
            set throttle_to to 1.
        } else if ship:verticalspeed >= 0 {
            // Still rising after ascent/flop — ease under hover so we start descending.
            set throttle_to to min(1, hover_throttle * 0.8).
        } else {
            // Coast until the suicide gate or final approach band.
            set throttle_to to 0.
        }
    }

    function getDirection {
        return steer_to.
    }

    function getThrottle {
        return throttle_to.
    }

    function getName {
        return "Landing (" + round(throttle_to, 2) + ")".
    }

    return lexicon(
        "isComplete", isComplete@,
        "update", update@,
        "getDirection", getDirection@,
        "getThrottle", getThrottle@,
        "getName", getName@
    ).
}
