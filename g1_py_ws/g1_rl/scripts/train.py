import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from envs.g1_stand_env import G1StandEnv
from stable_baselines3 import PPO

ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
urdf_path = os.path.join(ASSETS_DIR, "g1_23dof_rev_1_0.urdf")
MODEL_PATH = os.path.join(os.path.dirname(__file__), "..", "models", "g1_stand_v1")

env = G1StandEnv(urdf_path=urdf_path, render=False)  # no GUI = much faster

model = PPO.load(MODEL_PATH, env=env, device="cpu")
model.learn(total_timesteps=50_000)  # resumes, adds on top of existing training

os.makedirs(os.path.join(os.path.dirname(__file__), "..", "models"), exist_ok=True)
model.save(os.path.join(os.path.dirname(__file__), "..", "models", "g1_stand_v1"))

env.close()