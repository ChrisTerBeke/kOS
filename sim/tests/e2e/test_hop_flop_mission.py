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
    # Host peak ignores pad spikes; dense samples should also catch the flop.
    max_tip = result.snapshot.get("max_tip_above_1km_deg", 0.0)
    assert max_tip > 55, (
        f"expected belly-flop tip > 55° above 1 km, got {max_tip}; "
        f"snapshot={result.snapshot}"
    )
    sampled_tips = [
        s["tip_from_up_deg"]
        for s in result.samples
        if s.get("altitude", 0) > 1000 and "tip_from_up_deg" in s
    ]
    assert sampled_tips, f"expected samples above 1 km; count={len(result.samples)}"
    assert max(sampled_tips) > 55, (
        f"dense samples missed belly-flop tip above 1 km; "
        f"max_sampled={max(sampled_tips)}; sample_count={len(result.samples)}"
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
