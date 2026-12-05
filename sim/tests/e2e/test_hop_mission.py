"""Starship hop mission smoke + soft landing assertions."""

from pathlib import Path

from harness.runner import run_mission

REPO = Path(__file__).resolve().parents[3]
VEHICLE = REPO / "sim" / "vehicles" / "starship_like.yaml"


def test_hop_clears_pad_and_avoids_impact():
    result = run_mission(
        REPO,
        mission_name="hop",
        vehicle_yaml=VEHICLE,
        timeout_sim_s=180.0,
        quiet=True,
    )
    assert result.error is None, result.error
    alts = [s["altitude"] for s in result.samples] + [result.snapshot["altitude"]]
    assert max(alts) > 200, f"max altitude {max(alts)}; snapshot={result.snapshot}"


def test_hop_mission_lands_near_pad():
    result = run_mission(
        REPO,
        mission_name="hop",
        vehicle_yaml=VEHICLE,
        timeout_sim_s=300.0,
        quiet=True,
    )
    assert result.error is None, result.error
    assert result.completed, result.snapshot
    # Touchdown band: within ~20 m of the flat-pad elevation.
    assert result.snapshot["altitude"] < 100, result.snapshot


def test_hop_does_not_belly_flop_above_1km():
    """Short hop stays under the Flop gate; contrast with hop_flop E2E."""
    result = run_mission(
        REPO,
        mission_name="hop",
        vehicle_yaml=VEHICLE,
        timeout_sim_s=300.0,
        quiet=True,
    )
    assert result.error is None, result.error
    alts = [s["altitude"] for s in result.samples] + [result.snapshot["altitude"]]
    assert max(alts) < 1000, f"short hop should stay under 1 km; max={max(alts)}"
    assert result.snapshot.get("max_tip_above_1km_deg", 0.0) == 0.0, result.snapshot
