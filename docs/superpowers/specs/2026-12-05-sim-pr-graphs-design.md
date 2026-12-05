# kos-sim PR trajectory graphs — design

**Date:** 2026-12-05  
**Status:** Approved  
**Repo:** ChrisTerBeke/kOS  

## Goal

On pull requests that touch sim/mission code, post a sticky comment with PNG trajectory graphs for the E2E missions so reviewers can see flight shape without downloading artifacts.

## Decisions

| Topic | Choice |
| --- | --- |
| Missions | `hop`, `hop_flop`, `f9_test` |
| Series | altitude, throttle, tip-from-up vs time |
| Format | PNG via matplotlib (Agg) |
| Delivery | Sticky PR comment embedding images from orphan ref `ci-plots/pr-<n>` |
| Artifacts | Also upload PNGs as workflow artifacts |
| Cadence | After pytest on `pull_request` |

## Flow

1. Pytest passes (or graphs job runs after tests).
2. `python -m harness.report_missions` runs each mission, writes `sim/plots/<mission>.png`.
3. Force-push plots to orphan ref `ci-plots/pr-<number>`.
4. Create/update sticky PR comment with markdown images pointing at `raw.githubusercontent.com/.../ci-plots/pr-<n>/<mission>.png`.

## Out of scope

- Interactive HTML plots
- External image hosts
- Graphing every mission file under `programs/missions/`
