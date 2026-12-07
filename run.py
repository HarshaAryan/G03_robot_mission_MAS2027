# Group: G03 | Created: 2026-12-07 | Members: <NAMES>
"""Headless run: simulate, print a summary, save the waste chart."""
import argparse
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from model import RobotMission


def run(seed=0, out="results/step1_wastes.png", **params):
    model = RobotMission(seed=seed, **params)
    while model.running:
        model.step()
    df = model.datacollector.get_model_vars_dataframe()
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig, ax = plt.subplots(figsize=(8, 4))
    for col, color in (("Green waste", "green"), ("Yellow waste", "gold"),
                       ("Red waste", "red"), ("Stored", "black")):
        ax.plot(df.index, df[col], label=col, color=color)
    ax.set_xlabel("Step")
    ax.set_ylabel("Number of wastes")
    ax.set_title(f"Step 1 - agents without communication (seed {seed})")
    ax.legend()
    fig.tight_layout()
    fig.savefig(out, dpi=120)
    return model


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--max-steps", type=int, default=1000)
    args = parser.parse_args()
    m = run(seed=args.seed, max_steps=args.max_steps)
    print(f"steps={m.steps} stored={m.stored}/{m.target_stored} failed_actions={m.failed_actions}")
