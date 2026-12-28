# Minimal CPU PPO agent

Train Stable-Baselines3 PPO in a custom five-cell Gymnasium environment.
Start in a random cell from 0 to 3. Action 0 moves left and action 1 moves
right. Reaching cell 4 gives +1 and ends the episode. Each other move costs
0.01, and an episode times out after eight moves.

From this directory, using uv and Python 3.12:

```sh
uv venv --python 3.12
uv pip install --torch-backend cpu -r requirements.txt
uv run --no-project --offline python -m unittest -v
uv run --no-project --offline python train.py --steps 1024 --seed 7
```

Use a positive multiple of 64 steps so PPO completes whole rollouts.
Training uses one CPU thread. The script prints actual training steps and
the mean and standard deviation of returns over 20 deterministic-policy
episodes in a separate seeded environment. It does not save weights.
This toy exercise checks the training loop, not model quality on other tasks.
