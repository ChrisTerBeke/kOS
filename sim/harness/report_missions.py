from __future__ import annotations

import argparse
import json
from dataclasses import dataclass
from pathlib import Path

from harness.plot import plot_mission_trajectory
from harness.runner import MissionResult, run_mission

# E2E missions shown on PR trajectory comments.
DEFAULT_MISSIONS = ("hop", "hop_flop", "f9_test")

MISSION_VEHICLES = {
    "hop": "sim/vehicles/starship_like.yaml",
    "hop_flop": "sim/vehicles/starship_like.yaml",
    "f9_test": "sim/vehicles/f9_like.yaml",
}

MISSION_TIMEOUTS = {
    "hop": 300.0,
    "hop_flop": 500.0,
    "f9_test": 2500.0,
}


@dataclass
class MissionReport:
    mission: str
    result: MissionResult
    plot_path: Path


def report_missions(
    repo_root: Path,
    missions: tuple[str, ...] = DEFAULT_MISSIONS,
    out_dir: Path | None = None,
) -> list[MissionReport]:
    repo_root = repo_root.resolve()
    out_dir = (out_dir or (repo_root / "sim" / "plots")).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    reports: list[MissionReport] = []
    for mission in missions:
        vehicle_rel = MISSION_VEHICLES.get(mission, "sim/vehicles/f9_like.yaml")
        timeout = MISSION_TIMEOUTS.get(mission, 3600.0)
        result = run_mission(
            repo_root,
            mission_name=mission,
            vehicle_yaml=repo_root / vehicle_rel,
            timeout_sim_s=timeout,
            quiet=True,
        )
        plot_path = plot_mission_trajectory(result, mission, out_dir / f"{mission}.png")
        reports.append(MissionReport(mission=mission, result=result, plot_path=plot_path))
    return reports


def build_pr_comment_markdown(
    reports: list[MissionReport],
    *,
    owner: str,
    repo: str,
    plots_sha: str,
    plots_ref: str,
) -> str:
    """Markdown for a sticky PR comment embedding PNGs from an orphan plots ref."""
    lines = [
        "<!-- kos-sim-trajectories -->",
        "## kos-sim trajectories",
        "",
        f"Generated from `{plots_ref}` (`{plots_sha[:12]}`).",
        "",
    ]
    for report in reports:
        status = "completed" if report.result.completed and not report.result.error else "failed"
        snap = report.result.snapshot
        max_tip = snap.get("max_tip_above_1km_deg", snap.get("max_tip_from_up_deg", "n/a"))
        alt = snap.get("altitude")
        alt_s = f"{float(alt):.1f} m" if isinstance(alt, (int, float)) else "n/a"
        lines.append(f"### `{report.mission}` — {status}")
        lines.append("")
        lines.append(
            f"- samples: {len(report.result.samples)} · "
            f"final alt: {alt_s} · "
            f"max tip above 1 km: {max_tip}"
        )
        if report.result.error:
            lines.append(f"- error: `{report.result.error}`")
        # Cache-bust via commit SHA in the raw URL.
        url = (
            f"https://raw.githubusercontent.com/{owner}/{repo}/{plots_sha}/"
            f"{report.plot_path.name}"
        )
        lines.append("")
        lines.append(f"![{report.mission} trajectory]({url})")
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run E2E missions and write trajectory PNGs")
    parser.add_argument("--repo", type=Path, default=Path.cwd())
    parser.add_argument("--out", type=Path, default=None, help="Directory for PNG output")
    parser.add_argument(
        "--missions",
        nargs="+",
        default=list(DEFAULT_MISSIONS),
        help="Mission names to report",
    )
    parser.add_argument(
        "--json-summary",
        type=Path,
        default=None,
        help="Optional path to write a JSON summary of results",
    )
    args = parser.parse_args(argv)

    repo_root = args.repo.resolve()
    # Allow invoking from sim/ with --repo ..
    if not (repo_root / "programs").exists() and (repo_root.parent / "programs").exists():
        repo_root = repo_root.parent

    out_dir = args.out
    if out_dir is None:
        out_dir = repo_root / "sim" / "plots"
    elif not out_dir.is_absolute():
        out_dir = Path.cwd() / out_dir

    reports = report_missions(repo_root, missions=tuple(args.missions), out_dir=out_dir)
    summary = {
        "missions": [
            {
                "mission": r.mission,
                "completed": r.result.completed,
                "error": r.result.error,
                "plot": str(r.plot_path),
                "sample_count": len(r.result.samples),
                "snapshot": {
                    k: r.result.snapshot.get(k)
                    for k in (
                        "time",
                        "altitude",
                        "throttle",
                        "tip_from_up_deg",
                        "max_tip_from_up_deg",
                        "max_tip_above_1km_deg",
                    )
                },
            }
            for r in reports
        ]
    }
    if args.json_summary:
        args.json_summary.parent.mkdir(parents=True, exist_ok=True)
        args.json_summary.write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))
    failed = [r for r in reports if not r.result.completed or r.result.error]
    raise SystemExit(1 if failed else 0)


if __name__ == "__main__":
    main()
