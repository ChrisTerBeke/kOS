runOncePath("programs/helpers/CalculateUpDirection").  // #include "../../helpers/CalculateUpDirection.ks"
runOncePath("programs/helpers/GetThrustForStage").  // #include "../../helpers/GetThrustForStage.ks"

function Ascent {

    parameter target_altitude.

    local throttle_to is 0.
    local steer_to is calculateUpDirection().

    // Capture pad at maneuver start so we stay above the liftoff point.
    local landing_pad_latitude is ship:geoPosition:lat.
    local landing_pad_longitude is ship:geoPosition:lng.

    // Cascaded altitude → vertical-speed → throttle PIDs.
    local vertical_speed_pid is pidLoop(2, 0.2, 1.2).
    local vertical_acceleration_pid is pidLoop(2, 0.1, 0.2).

    function isComplete {
        local height_above_ground is ship:altitude - ship:geoPosition:terrainHeight.
        return height_above_ground >= target_altitude.
    }

    function update {

        // Keep pointing to a line straight above the landing pad.
        local latitude_from_pad is landing_pad_latitude - ship:geoPosition:lat.
        local longitude_from_pad is landing_pad_longitude - ship:geoPosition:lng.
        set steer_to to up + r((-latitude_from_pad * 100) + 2, -longitude_from_pad * 500, 180).

        local height_above_ground is ship:altitude - ship:geoPosition:terrainHeight.
        local g_force is ship:body:mu / (ship:body:radius + ship:altitude) ^ 2.
        local maximum_vertical_acceleration is getThrustForStage() / ship:mass.
        if maximum_vertical_acceleration <= 0 {
            set throttle_to to 0.
            return.
        }

        local altitude_error is target_altitude - height_above_ground.
        local minimum_vertical_speed is min(0, 0 - sqrt(abs(altitude_error) * 2 * max(0.1, maximum_vertical_acceleration - g_force))).
        local maximum_vertical_speed is min(35, sqrt(abs(altitude_error) * 2 * g_force)).

        set vertical_speed_pid:setPoint to target_altitude.
        set vertical_speed_pid:minOutput to minimum_vertical_speed.
        set vertical_speed_pid:maxOutput to maximum_vertical_speed.
        local target_vertical_speed is vertical_speed_pid:update(time:seconds, height_above_ground).

        set vertical_acceleration_pid:setPoint to target_vertical_speed.
        local target_vertical_acceleration is vertical_acceleration_pid:update(time:seconds, ship:verticalspeed).

        set throttle_to to max(0.1, min(1, target_vertical_acceleration / maximum_vertical_acceleration)).
    }

    function getDirection {
        return steer_to.
    }

    function getThrottle {
        return throttle_to.
    }

    function getName {
        return "Ascent (" + round(throttle_to, 2) + ")".
    }

    return lexicon(
        "isComplete", isComplete@,
        "update", update@,
        "getDirection", getDirection@,
        "getThrottle", getThrottle@,
        "getName", getName@
    ).
}
