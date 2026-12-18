"""Build the three figures of the public write-up from committed aggregate result files.

  python3 -B docs/showcase/make_figures.py        (from the repository root; writes docs/showcase/figures/*.svg)

No competition row is read: every number comes from research_730_adsb_learner/results/*.json and results/upbeat-goblin_v*.json,
which hold aggregates only. The three public-leaderboard scores of other teams are quoted from their public READMEs
(github.com/prc-data-challenge-2026, read 11 November 2026) and are the only constants typed in here.
The output is deterministic (no date, fixed hash salt), so a re-run gives byte-identical files.
"""
import glob
import json
import re
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PILOTS = ROOT / "research_730_adsb_learner/results"
OUT = ROOT / "docs/showcase/figures"

SURFACE, INK, MUTED, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e4e3df"
BLUE, ORANGE = "#2a78d6", "#eb6834"  # categorical slots 1 and 2 of the validated reference palette
OTHER_TEAMS = [("1st place, charming-eel", 214.7479), ("2nd place, zesty-puzzle", 221.46), ("3rd place, youthful-giraffe", 223.3071)]

plt.rcParams.update({
    "svg.fonttype": "path", "svg.hashsalt": "taxi-out", "font.size": 10.5, "font.family": "DejaVu Sans",
    "figure.facecolor": SURFACE, "axes.facecolor": SURFACE, "savefig.facecolor": SURFACE,
    "text.color": INK, "axes.labelcolor": MUTED, "xtick.color": MUTED, "ytick.color": INK,
    "axes.edgecolor": GRID, "axes.spines.top": False, "axes.spines.right": False, "axes.spines.left": False,
    "xtick.major.size": 0, "ytick.major.size": 0, "axes.axisbelow": True,
})


def load(name):
    return json.loads((PILOTS / name).read_text(encoding="utf-8"))


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT / name, format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    print("wrote", (OUT / name).relative_to(ROOT))


def corrector_gain():
    p6, p7, p13, p14 = (load(f"pilot{n}_screen.json") for n in (6, 7, 13, 14))
    fj, nd = p14["feb_jun_judged"]["rmse"], p13["B_neighbour_vs_own_judged"]["rmse"]
    rows = [  # label, split, base, with corrector
        ("January / July", "corrector fitted on other days of the same months", p6["rmse"]["base_ensemble"], p6["rmse"]["stack"]),
        ("February / June", "corrector fitted on January / July rows only", fj["base"], fj["old"]),
        ("February / June", "corrector fitted on week blocks of its own months", fj["base"], fj["new"]),
        ("November / December", "corrector fitted on other days of the same months", nd["base"], nd["old"]),
        ("Four months, weaker base", "fitted on one month pair, applied to the other", p7["rmse"]["base"], p7["rmse"]["stack"]),
    ]
    fig, ax = plt.subplots(figsize=(9.2, 4.6))
    fig.subplots_adjust(left=0.37, right=0.93, top=0.80, bottom=0.14)
    for i, (label, split, base, new) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.plot([new, base], [y, y], color=GRID, linewidth=4, solid_capstyle="round", zorder=1)
        ax.scatter([base], [y], s=70, color=ORANGE, edgecolor=SURFACE, linewidth=1.5, zorder=3)
        ax.scatter([new], [y], s=70, color=BLUE, edgecolor=SURFACE, linewidth=1.5, zorder=3)
        ax.text(new - 2.2, y, f"{new:.1f}", ha="right", va="center", color=INK)
        ax.text(base + 2.2, y, f"{base:.1f}", ha="left", va="center", color=MUTED)
        ax.text((new + base) / 2, y + 0.27, f"−{base - new:.1f} s", ha="center", va="bottom", color=INK, fontweight="bold", fontsize=10)
        ax.text(-0.02, y + 0.12, label, transform=ax.get_yaxis_transform(), ha="right", va="center", color=INK, fontsize=10.5)
        ax.text(-0.02, y - 0.22, split, transform=ax.get_yaxis_transform(), ha="right", va="center", color=MUTED, fontsize=8)
    ax.set_yticks([])
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.set_xlim(155, 232)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Main-lane RMSE in seconds, 2025 months (lower is better)")
    fig.text(0.03, 0.93, "Open ADS-B ground tracks take 15 to 30 s off a strong tabular ensemble", fontsize=13, fontweight="bold")
    fig.text(0.03, 0.875, "The ensemble never saw the evaluated months; how the corrector was split differs per row.", color=MUTED, fontsize=9.5)
    handles = [plt.Line2D([], [], marker="o", linestyle="", color=ORANGE, markersize=8, label="Ensemble alone"),
               plt.Line2D([], [], marker="o", linestyle="", color=BLUE, markersize=8, label="Ensemble + ADS-B corrector")]
    ax.legend(handles=handles, loc="lower right", bbox_to_anchor=(1.0, 1.0), ncol=2, frameon=False, fontsize=9.5, labelcolor=INK,
              handletextpad=0.2, columnspacing=1.4, borderaxespad=0.2)
    save(fig, "corrector_gain.svg")


def airport_gain():
    gain = load("pilot6_screen.json")["airports"]
    matched = load("pilot_screen.json")["coverage"]
    order = sorted(gain, key=lambda a: gain[a]["vs_base"])
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    fig.subplots_adjust(left=0.10, right=0.78, top=0.76, bottom=0.14)
    values = [gain[a]["vs_base"] / 1000 for a in order]
    ax.barh(range(len(order)), values, height=0.58, color=BLUE)
    for y, (a, v) in enumerate(zip(order, values)):
        ax.text(max(v, 0) + 0.18, y, f"{v:.1f}", va="center", ha="left", color=INK)
        ax.text(1.16, y, f"{100 * matched[a]['matched']:.0f} %", transform=ax.get_yaxis_transform(), va="center", ha="right", color=INK)
    ax.text(1.16, len(order) - 0.25, "Departures with\na matched track", transform=ax.get_yaxis_transform(), va="bottom", ha="right",
            color=MUTED, fontsize=9)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_ylim(-0.6, len(order) - 0.4)
    ax.set_xlim(-0.6, 14.5)
    ax.axvline(0, color=MUTED, linewidth=0.8)
    ax.grid(axis="x", color=GRID, linewidth=0.8)
    ax.set_xlabel("Squared-error gain per departure over the ensemble, thousand s² (January / July 2025)")
    fig.text(0.03, 0.93, "The gain follows track coverage, but coverage does not rank the airports", fontsize=13, fontweight="bold")
    fig.text(0.03, 0.875, "No track at Istanbul (LTFM), so nothing to correct; Heathrow (EGLL) is fully covered and gains half of Amsterdam (EHAM).",
             color=MUTED, fontsize=9.5)
    save(fig, "airport_gain.svg")


def score_timeline():
    scores = {}
    for path in glob.glob(str(ROOT / "results/upbeat-goblin_v*.json")):
        if "manifest" in path:
            continue
        score = json.loads(Path(path).read_text(encoding="utf-8")).get("score")
        if score is not None:
            scores[int(re.search(r"_v(\d+)", path).group(1))] = score
    versions = sorted(scores)
    best, running = [], float("inf")
    for v in versions:
        running = min(running, scores[v])
        best.append(running)
    fig, ax = plt.subplots(figsize=(9.2, 4.8))
    fig.subplots_adjust(left=0.09, right=0.74, top=0.80, bottom=0.14)
    ax.step(versions, best, where="post", color=BLUE, linewidth=2, zorder=2)
    ax.scatter(versions, [scores[v] for v in versions], s=26, color=BLUE, edgecolor=SURFACE, linewidth=1, zorder=3)
    first, last = versions[0], min(scores, key=scores.get)
    ax.annotate(f"v{first}: {scores[first]:.1f}", (first, scores[first]), xytext=(6, 6), textcoords="offset points", color=INK)
    ax.annotate(f"v{last}: {scores[last]:.1f}", (last, scores[last]), xytext=(-4, -15), textcoords="offset points", color=INK, ha="right")
    for name, value in OTHER_TEAMS:
        ax.axhline(value, color=ORANGE, linewidth=1, linestyle=(0, (4, 3)), zorder=1)
    for (name, value), dy in zip(OTHER_TEAMS, (-0.9, -0.4, 1.3)):
        ax.text(1.015, value + dy, f"{name}: {value:.1f}", transform=ax.get_yaxis_transform(), va="center", ha="left", color=MUTED, fontsize=9)
    ax.set_xlim(first - 1.5, versions[-1] + 1.5)
    ax.set_ylim(208, 276)
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_xlabel("Scored upload of this project (version number)")
    ax.set_ylabel("Public leaderboard RMSE, seconds")
    ax.tick_params(axis="y", colors=MUTED)
    fig.text(0.03, 0.93, f"{scores[first]:.0f} to {scores[last]:.0f} s in the competition, about 30 s short of the winner", fontsize=13, fontweight="bold")
    fig.text(0.03, 0.875, "All departures of January and July 2026. Dots: each scored upload; line: best so far; dashed: the top three teams' scores.",
             color=MUTED, fontsize=9.5)
    save(fig, "score_timeline.svg")


if __name__ == "__main__":
    corrector_gain()
    airport_gain()
    score_timeline()
