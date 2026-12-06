from pathlib import Path

from harness.plot import plot_mission_trajectory
from harness.report_missions import MissionReport, build_pr_comment_markdown
from harness.runner import MissionResult


def test_plot_mission_trajectory_writes_png(tmp_path: Path):
    result = MissionResult(
        completed=True,
        snapshot={"time": 2.0, "altitude": 10.0, "throttle": 0.0, "tip_from_up_deg": 0.0},
        samples=[
            {"time": 0.0, "altitude": 0.0, "throttle": 0.0, "tip_from_up_deg": 0.0},
            {"time": 1.0, "altitude": 50.0, "throttle": 1.0, "tip_from_up_deg": 10.0},
            {"time": 2.0, "altitude": 10.0, "throttle": 0.2, "tip_from_up_deg": 5.0},
        ],
    )
    out = plot_mission_trajectory(result, "demo", tmp_path / "demo.png")
    assert out.exists()
    assert out.stat().st_size > 1000


def test_build_pr_comment_markdown_embeds_raw_urls():
    result = MissionResult(
        completed=True,
        snapshot={
            "altitude": 73.0,
            "max_tip_above_1km_deg": 70.0,
        },
        samples=[{}],
    )
    md = build_pr_comment_markdown(
        [
            MissionReport(
                mission="hop_flop",
                result=result,
                plot_path=Path("hop_flop.png"),
            )
        ],
        owner="ChrisTerBeke",
        repo="kOS",
        plots_sha="abc123def456",
        plots_ref="ci-plots/pr-6",
    )
    assert "kos-sim trajectories" in md
    assert "![hop_flop trajectory](https://raw.githubusercontent.com/ChrisTerBeke/kOS/abc123def456/hop_flop.png)" in md
