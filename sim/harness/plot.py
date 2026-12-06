from __future__ import annotations

from pathlib import Path
from typing import Any, Sequence

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from harness.runner import MissionResult


def plot_mission_trajectory(
    result: MissionResult,
    mission_name: str,
    output_path: Path,
) -> Path:
    """Write a PNG with altitude, tip, and throttle vs time."""
    samples = _usable_samples(result)
    times = [float(s.get("time", 0.0)) for s in samples]
    alts = [float(s.get("altitude", 0.0)) for s in samples]
    tips = [float(s.get("tip_from_up_deg", 0.0)) for s in samples]
    throttles = [float(s.get("throttle", 0.0)) for s in samples]

    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    fig, axes = plt.subplots(3, 1, sharex=True, figsize=(10, 7), constrained_layout=True)
    status = "ok" if result.completed and not result.error else f"FAIL: {result.error}"
    fig.suptitle(f"kos-sim · {mission_name} ({status})")

    axes[0].plot(times, alts, color="#1f77b4", linewidth=1.2)
    axes[0].set_ylabel("altitude (m)")
    axes[0].grid(True, alpha=0.3)

    axes[1].plot(times, tips, color="#ff7f0e", linewidth=1.2)
    axes[1].set_ylabel("tip from up (°)")
    axes[1].grid(True, alpha=0.3)

    axes[2].plot(times, throttles, color="#2ca02c", linewidth=1.2)
    axes[2].set_ylabel("throttle")
    axes[2].set_xlabel("time (s)")
    axes[2].set_ylim(-0.05, 1.05)
    axes[2].grid(True, alpha=0.3)

    fig.savefig(output_path, dpi=120)
    plt.close(fig)
    return output_path


def _usable_samples(result: MissionResult) -> list[dict[str, Any]]:
    samples: Sequence[dict[str, Any]] = result.samples or []
    if samples:
        return list(samples)
    if result.snapshot:
        return [result.snapshot]
    return [{"time": 0.0, "altitude": 0.0, "tip_from_up_deg": 0.0, "throttle": 0.0}]
