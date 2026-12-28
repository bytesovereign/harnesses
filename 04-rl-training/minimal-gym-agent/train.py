"""Train PPO on a five-cell line, then evaluate on a separate environment."""

import argparse

import gymnasium as gym
import torch
from stable_baselines3 import PPO
from stable_baselines3.common.evaluation import evaluate_policy
from stable_baselines3.common.monitor import Monitor


class LineWorld(gym.Env):
    def __init__(self):
        self.observation_space = gym.spaces.Discrete(5)
        self.action_space = gym.spaces.Discrete(2)

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        self.position = int(self.np_random.integers(4))
        self.steps = 0
        return self.position, {}

    def step(self, action):
        if not self.action_space.contains(action):
            raise ValueError("Expected 0 (left) or 1 (right)")
        self.position = max(0, self.position + (1 if action else -1))
        self.steps += 1
        reached = self.position == 4
        timeout = self.steps >= 8 and not reached
        return self.position, 1.0 if reached else -0.01, reached, timeout, {}


def train(steps, seed):
    torch.set_num_threads(1)
    model = PPO(
        "MlpPolicy",
        LineWorld(),
        device="cpu",
        seed=seed,
        n_steps=64,
        batch_size=32,
        learning_rate=0.003,
        n_epochs=4,
    )
    return model.learn(total_timesteps=steps)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--steps", type=int, default=1024)
    parser.add_argument("--seed", type=int, default=7)
    args = parser.parse_args()
    if args.steps <= 0 or args.steps % 64:
        parser.error("--steps must be a positive multiple of 64")
    if not 0 <= args.seed < 2**32 - 1:
        parser.error("--seed must be between 0 and 4294967294")
    model = train(args.steps, args.seed)
    with Monitor(LineWorld()) as env:
        env.reset(seed=args.seed + 1)
        mean, std = evaluate_policy(model, env, n_eval_episodes=20, deterministic=True)
    print(f"device={model.device} steps={model.num_timesteps} seed={args.seed}")
    print(f"episodes=20 mean_return={mean:.4f} std_return={std:.4f}")


if __name__ == "__main__":
    main()
