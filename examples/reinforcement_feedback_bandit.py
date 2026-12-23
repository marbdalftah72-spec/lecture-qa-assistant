"""Reinforcement-learning example: learn a retrieval setting from feedback.

Standalone, standard-library-only illustration of a multi-armed bandit
(UCB1) applied to a lecture question-answering setting:

- arm    = one retrieval configuration (e.g. a minimum-score threshold
           variant used when deciding whether to answer or refuse)
- reward = 1 when the reader marks the cited answer helpful, else 0
- policy = UCB1: try every arm once, then balance exploiting the arm
           with the best observed reward rate against exploring arms
           that have been tried rarely.

This file is NOT wired into the lecture_qa core and changes no existing
behaviour. The demo below uses a clearly synthetic reward environment
(fixed probabilities, fixed seed) so the learning dynamics can be seen
without collecting any real user data. Before using anything like this
on real feedback, log the chosen arm and its selection probability,
keep a held-out evaluation, and compare against the fixed default
configuration offline first.

Run:  python examples/reinforcement_feedback_bandit.py
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass, field


@dataclass
class UCB1Bandit:
    """UCB1 policy over a fixed set of named arms."""

    arms: list[str]
    counts: list[int] = field(init=False)
    rewards: list[float] = field(init=False)

    def __post_init__(self) -> None:
        if not self.arms:
            raise ValueError("at least one arm is required")
        self.counts = [0] * len(self.arms)
        self.rewards = [0.0] * len(self.arms)

    def select(self) -> int:
        """Return the index of the next arm to try."""
        for i, count in enumerate(self.counts):
            if count == 0:  # explore each arm once first
                return i
        total = sum(self.counts)
        return max(
            range(len(self.arms)),
            key=lambda i: self.rewards[i] / self.counts[i]
            + math.sqrt(2.0 * math.log(total) / self.counts[i]),
        )

    def update(self, arm: int, reward: float) -> None:
        if not 0 <= arm < len(self.arms):
            raise IndexError(f"arm index out of range: {arm}")
        if reward not in (0.0, 1.0):
            raise ValueError("reward must be 0.0 (not helpful) or 1.0 (helpful)")
        self.counts[arm] += 1
        self.rewards[arm] += reward

    def summary(self) -> list[tuple[str, int, float]]:
        """(arm name, times tried, mean reward) per arm."""
        return [
            (name, count, (total / count if count else 0.0))
            for name, count, total in zip(self.arms, self.counts, self.rewards)
        ]


def run_demo(rounds: int = 300, seed: int = 7) -> UCB1Bandit:
    """Simulate feedback on synthetic arms; returns the trained bandit.

    The probabilities below are invented for demonstration only and say
    nothing about any real configuration's quality.
    """
    arms = ["threshold-low", "threshold-default", "threshold-high"]
    synthetic_helpful_rate = [0.45, 0.70, 0.55]  # demo only, not measured
    rng = random.Random(seed)
    bandit = UCB1Bandit(arms)
    for _ in range(rounds):
        arm = bandit.select()
        reward = 1.0 if rng.random() < synthetic_helpful_rate[arm] else 0.0
        bandit.update(arm, reward)
    return bandit


if __name__ == "__main__":
    result = run_demo()
    print("Synthetic demo (invented reward rates, seed=7, 300 rounds):")
    for name, tried, mean in result.summary():
        print(f"  {name:18s} tried={tried:3d}  mean reward={mean:.3f}")
    best = max(result.summary(), key=lambda row: row[2])[0]
    print(f"Arm with the best observed mean reward: {best}")
