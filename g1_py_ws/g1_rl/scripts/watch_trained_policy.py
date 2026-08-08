import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from envs.g1_stand_env import G1StandEnv
from stable_baselines3 import PPO

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
urdf_path = os.path.join(ASSETS_DIR, "g1_23dof_rev_1_0.urdf")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "g1_stand_v1")

env = G1StandEnv(urdf_path=urdf_path, render=True)  # GUI on, so you can watch it
model = PPO.load(MODEL_PATH, device="cpu")

N_EPISODES = 100
results = []

for _ in range(N_EPISODES):
    obs, info = env.reset()
    for i in range(5000):
        action, _states = model.predict(obs, deterministic=True)
        obs, reward, terminated, truncated, info = env.step(action)
        if terminated:
            results.append(("fell", i))
            break
        elif truncated:
            results.append(("survived", i + 1))
            break

for outcome, steps in results:
    print(f"{outcome} at step {steps}")

if (fall_steps := [s for o, s in results if o == "fell"]):
    print(f"Average fall step: {sum(fall_steps) / len(fall_steps):.0f}")
print(f"Survived full run: {sum(o == 'survived' for o, _ in results)}/{N_EPISODES}")

env.close()