import sys, os

# Add the parent directory to the Python path so that we can import modules from there
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from envs.g1_stand_env import G1StandEnv

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
urdf_path = os.path.join(ASSETS_DIR, "g1_23dof_rev_1_0.urdf")

env = G1StandEnv(urdf_path=urdf_path, render=True)
obs, info = env.reset()

for i in range(500):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated:
        print(f"Fell at step {i}")
        break
    elif truncated:
        print(f"Survived the full episode ({i+1} steps, no fall)")
        break

env.close()