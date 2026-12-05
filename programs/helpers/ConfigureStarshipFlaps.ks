// Configure Starship hinge flaps for belly-flop or engines-down attitudes.
// Expects four ModuleRoboticServoHinge parts in craft order:
//   [0] bottom right, [1] bottom left, [2] top left, [3] top right.
// Returns true when flaps were found and updated; false when the craft has none.
function configureStarshipFlaps {
    parameter bottom_angle.
    parameter top_angle.

    local flaps is ship:modulesNamed("ModuleRoboticServoHinge").
    if flaps:length < 4 {
        return false.
    }

    flaps[1]:setField("Target Angle", bottom_angle).
    flaps[0]:setField("Target Angle", bottom_angle).
    flaps[2]:setField("Target Angle", top_angle).
    flaps[3]:setField("Target Angle", top_angle).
    return true.
}
