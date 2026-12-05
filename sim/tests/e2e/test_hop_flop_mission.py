"""Starship hop_flop mission: ascent past 1 km, belly-flop, soft landing."""

from pathlib import Path

from harness.runner import run_mission

REPO = Path(__file__).resolve().parents[3]
VEHICLE = REPO / "sim" / "vehicles" / "starship_like.yaml"


def test_hop_flop_reaches_flop_altitude():
    result = run_mission(
        REPO,
        mission_name="hop_flop",
        vehicle_yaml=VEHICLE,
        timeout_sim_s=300.0,
        quiet=True,
    )
    assert result.error is None, result.error
    alts = [s["altitude"] for s in result.samples] + [result.snapshot["altitude"]]
    assert max(alts) > 1000, f"max altitude {max(alts)}; snapshot={result.snapshot}"


def test_hop_flop_tilts_for_belly_flop():
    result = run_mission(
        REPO,
        mission_name="hop_flop",
        vehicle_yaml=VEHICLE,
        timeout_sim_s=400.0,
        quiet=True,
    )
    assert result.error is None, result.error
    max_tip = result.snapshot.get("max_tip_from_up_deg", 0.0)
    assert max_tip > 55, (
        f"expected belly-flop tip > 55°, got {max_tip}; "
        f"snapshot={result.snapshot}"
    )


def test_hop_flop_mission_lands_near_pad():
    result = run_mission(
        REPO,
        mission_name="hop_flop",
        vehicle_yaml=VEHICLE,
        timeout_sim_s=500.0,
        quiet=True,
    )
    assert result.error is None, result.error
    assert result.completed, result.snapshot
    assert result.snapshot["altitude"] < 100, result.snapshot
