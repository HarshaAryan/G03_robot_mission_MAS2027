# Group: G03 | Created: 2026-12-07
"""Headless runs.

python run.py --seed 0     one run: prints a summary, saves results/step1_wastes.png
python run.py --batch      seeds 0-9 (brief 1.5): prints mean and std, saves
                           results/step1_batch.csv and results/step1_batch.png
"""
import argparse
import csv
import os
import statistics

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from model import RobotMission

REFERENCE_SEEDS = range(10)  # brief 1.5: the ten runs of an experiment use seeds 0 to 9


def simulate(seed=0, **params):
    model = RobotMission(seed=seed, **params)
    while model.running:
        model.step()
    return model


def run(seed=0, out="results/step1_wastes.png", **params):
    model = simulate(seed, **params)
    df = model.datacollector.get_model_vars_dataframe()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4))
    for col, color in (("Green waste", "green"), ("Yellow waste", "gold"),
                       ("Red waste", "red"), ("Stored", "black")):
        ax.plot(df.index, df[col], label=col, color=color)
    ax.set_xlabel("Step")
    ax.set_ylabel("Number of wastes")
    ax.set_title(f"Step 1 - agents without communication (reference config, seed {seed})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out, dpi=120)
    plt.close(fig)
    return model


def batch(seeds=REFERENCE_SEEDS, out_dir="results", **params):
    rows, stored_curves = [], []
    for seed in seeds:
        m = simulate(seed, **params)
        rows.append({"seed": seed, "steps": m.steps, "stored": m.stored,
                     "target": m.target_stored, "complete": m.stored == m.target_stored,
                     "failed_actions": m.failed_actions})
        stored_curves.append(list(m.datacollector.get_model_vars_dataframe()["Stored"]))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "step1_batch.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    # Mean and std of stored wastes per step across seeds (each curve is padded
    # with its final value after its run ends).
    horizon = max(len(c) for c in stored_curves)
    padded = [c + [c[-1]] * (horizon - len(c)) for c in stored_curves]
    mean = [statistics.mean(col) for col in zip(*padded)]
    std = [statistics.pstdev(col) for col in zip(*padded)]
    fig, ax = plt.subplots(figsize=(8, 4))
    for c in padded:
        ax.plot(c, color="grey", alpha=0.3, linewidth=0.8)
    ax.plot(mean, color="black", label="mean over seeds")
    ax.fill_between(range(horizon), [max(0, m - s) for m, s in zip(mean, std)],
                    [m + s for m, s in zip(mean, std)], color="black", alpha=0.12,
                    label="mean +/- 1 std")
    ax.set_xlabel("Step")
    ax.set_ylabel("Red wastes stored")
    ax.set_title(f"Step 1 - reference config, seeds {seeds[0]}-{seeds[-1]}")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "step1_batch.png"), dpi=120)
    plt.close(fig)
    return rows


def describe(values):
    return f"mean {statistics.mean(values):.1f}, std {statistics.stdev(values):.1f}, " \
           f"min {min(values)}, max {max(values)}"


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--max-steps", type=int, default=2000)
    parser.add_argument("--batch", action="store_true", help="run the reference seeds 0-9")
    args = parser.parse_args()
    if args.batch:
        rows = batch(max_steps=args.max_steps)
        print(f"complete: {sum(r['complete'] for r in rows)}/{len(rows)}")
        print("steps:", describe([r["steps"] for r in rows]))
        print("failed actions:", describe([r["failed_actions"] for r in rows]))
    else:
        m = run(seed=args.seed, max_steps=args.max_steps)
        print(f"steps={m.steps} stored={m.stored}/{m.target_stored} failed_actions={m.failed_actions}")
