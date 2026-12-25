# Group: G03 | Created: 2026-12-07
"""Headless runs.

python run.py --seed 0                   one run: summary + results/step1_wastes.png
python run.py --batch                    seeds 0-9 (brief 1.5): mean and std,
                                         results/step1_batch.csv and .png
python run.py --batch --communication    same with step 2 messages (results/step2_*)
python run.py --compare                  step 1 vs step 2 on seeds 0-9:
                                         results/step2_vs_step1.csv and .png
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


def stage(params):
    return "step2" if params.get("communication") else "step1"


def red_wait_share(model):
    """Percentage of steps with at least one red waste waiting on the grid."""
    df = model.datacollector.get_model_vars_dataframe()
    return round(100 * (df["Red waste"] > 0).mean(), 1)


def run(seed=0, out=None, **params):
    out = out or f"results/{stage(params)}_wastes.png"
    model = simulate(seed, **params)
    df = model.datacollector.get_model_vars_dataframe()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4))
    for col, color in (("Green waste", "green"), ("Yellow waste", "gold"),
                       ("Red waste", "red"), ("Stored", "black")):
        ax.plot(df.index, df[col], label=col, color=color)
    ax.set_xlabel("Step")
    ax.set_ylabel("Number of wastes")
    title = "with communication" if params.get("communication") else "without communication"
    ax.set_title(f"{stage(params).capitalize()} - agents {title} (reference config, seed {seed})")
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
                     "failed_actions": m.failed_actions, "messages": m.comm.total_sent,
                     "red_wait_pct": red_wait_share(m)})
        stored_curves.append(list(m.datacollector.get_model_vars_dataframe()["Stored"]))

    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, f"{stage(params)}_batch.csv"), "w", newline="") as f:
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
    ax.set_title(f"{stage(params).capitalize()} - reference config, seeds {seeds[0]}-{seeds[-1]}")
    ax.legend(loc="lower right")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, f"{stage(params)}_batch.png"), dpi=120)
    plt.close(fig)
    return rows


def compare(seeds=REFERENCE_SEEDS, out_dir="results", **params):
    """Step 1 vs step 2 on the same seeds: per-seed table and a paired chart."""
    s1 = batch(seeds, out_dir, communication=False, **params)
    s2 = batch(seeds, out_dir, communication=True, **params)
    rows = [{"seed": a["seed"], "steps_step1": a["steps"], "steps_step2": b["steps"],
             "failed_step1": a["failed_actions"], "failed_step2": b["failed_actions"],
             "messages_step2": b["messages"],
             "red_wait_pct_step1": a["red_wait_pct"], "red_wait_pct_step2": b["red_wait_pct"]}
            for a, b in zip(s1, s2)]
    with open(os.path.join(out_dir, "step2_vs_step1.csv"), "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)

    fig, ax = plt.subplots(figsize=(8, 4))
    for r in rows:
        ax.plot([0, 1], [r["steps_step1"], r["steps_step2"]], color="grey", alpha=0.5,
                marker="o", markersize=4)
    for x, key, label in ((0, "steps_step1", "step 1"), (1, "steps_step2", "step 2")):
        vals = [r[key] for r in rows]
        ax.errorbar(x, statistics.mean(vals), yerr=statistics.stdev(vals), color="black",
                    marker="s", markersize=8, capsize=6, linewidth=2)
    ax.set_xticks([0, 1], ["Step 1\nno communication", "Step 2\nhand-over messages"])
    ax.set_xlim(-0.4, 1.4)
    ax.set_ylabel("Steps to store all 3 red wastes")
    ax.set_title(f"Same seeds {seeds[0]}-{seeds[-1]}: grey = one seed, black = mean +/- 1 std")
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, "step2_vs_step1.png"), dpi=120)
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
    parser.add_argument("--communication", action="store_true", help="step 2: robots send messages")
    parser.add_argument("--compare", action="store_true", help="step 1 vs step 2 on seeds 0-9")
    args = parser.parse_args()
    if args.compare:
        rows = compare(max_steps=args.max_steps)
        for key in ("steps_step1", "steps_step2", "failed_step1", "failed_step2",
                    "messages_step2", "red_wait_pct_step1", "red_wait_pct_step2"):
            print(f"{key}:", describe([r[key] for r in rows]))
    elif args.batch:
        rows = batch(max_steps=args.max_steps, communication=args.communication)
        print(f"complete: {sum(r['complete'] for r in rows)}/{len(rows)}")
        for key in ("steps", "failed_actions", "messages", "red_wait_pct"):
            print(f"{key}:", describe([r[key] for r in rows]))
    else:
        m = run(seed=args.seed, max_steps=args.max_steps, communication=args.communication)
        print(f"steps={m.steps} stored={m.stored}/{m.target_stored} "
              f"failed_actions={m.failed_actions} messages={m.comm.total_sent}")
