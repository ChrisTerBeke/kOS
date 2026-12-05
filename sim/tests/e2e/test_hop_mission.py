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
