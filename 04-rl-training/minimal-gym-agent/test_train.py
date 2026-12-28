import unittest

from stable_baselines3.common.env_checker import check_env

from train import LineWorld, train


class AgentTests(unittest.TestCase):
    def test_environment(self):
        check_env(LineWorld(), warn=True)

    def test_terminal_reward(self):
        env = LineWorld()
        start, _ = env.reset(seed=7)
        for step in range(1, 5 - start):
            state, reward, done, truncated, _ = env.step(1)
            self.assertEqual(state, start + step)
            self.assertEqual(done, state == 4)
            self.assertEqual(reward, 1.0 if done else -0.01)
            self.assertFalse(truncated)
        self.assertTrue(done)

    def test_boundary_and_timeout(self):
        env = LineWorld()
        env.reset(seed=9)
        for step in range(1, 9):
            state, _, done, truncated, _ = env.step(0)
            self.assertFalse(done)
            self.assertEqual(truncated, step == 8)
        self.assertEqual(state, 0)
        self.assertEqual(env.reset(seed=9), LineWorld().reset(seed=9))
        with self.assertRaises(ValueError):
            env.step(2)

    def test_cpu_training(self):
        model = train(64, seed=7)
        self.assertEqual(model.device.type, "cpu")
        self.assertEqual(model.num_timesteps, 64)
        self.assertIn(int(model.predict(0, deterministic=True)[0].item()), (0, 1))


if __name__ == "__main__":
    unittest.main()
