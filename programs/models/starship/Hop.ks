runOncePath("programs/helpers/CalculateUpDirection").  // #include "../../helpers/CalculateUpDirection.ks"
runOncePath("programs/models/CountDown").  // #include "../CountDown.ks"
runOncePath("programs/models/WaitUntil").  // #include "../WaitUntil.ks"
runOncePath("programs/models/starship/Ascent").  // #include "./Ascent.ks"
runOncePath("programs/models/starship/Flop").  // #include "./Flop.ks"
runOncePath("programs/models/starship/Landing").  // #include "./Landing.ks"

function Hop {

    // Peak altitude above terrain for the hop.
    parameter target_altitude.

    local launch_countdown_seconds is 3.

    // Short hops stay engines-down (ascent → landing). Taller hops insert a
    // belly-flop between peak and the landing burn.
    local maneuvers is queue(
        CountDown(launch_countdown_seconds),
        Ascent(target_altitude)
    ).
    if target_altitude > 1000 {
        maneuvers:push(Flop()).
    }
    maneuvers:push(Landing()).

    local active_maneuver is WaitUntil(time).
    local throttle_to is 0.
    local steer_to is calculateUpDirection().

    function isComplete {
        return active_maneuver:isComplete() and maneuvers:length = 0.
    }

    function update {
        _executeActiveManeuver().
        if active_maneuver:isComplete() and maneuvers:length > 0 {
            set active_maneuver to maneuvers:pop().
        }
    }

    function getDirection {
        return steer_to.
    }

    function getThrottle {
        return throttle_to.
    }

    function getName {
        return "Hop - " + active_maneuver:getName().
    }

    function _executeActiveManeuver {
        active_maneuver:update().
        set throttle_to to active_maneuver:getThrottle().
        set steer_to to active_maneuver:getDirection().
    }

    return lexicon(
        "isComplete", isComplete@,
        "update", update@,
        "getDirection", getDirection@,
        "getThrottle", getThrottle@,
        "getName", getName@
    ).
}
