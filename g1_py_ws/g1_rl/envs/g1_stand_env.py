import gymnasium as gym
from gymnasium import spaces
import numpy as np
import pybullet as p
import pybullet_data

LEG_JOINTS = [
    "left_hip_pitch_joint", "left_hip_roll_joint", "left_hip_yaw_joint",
    "left_knee_joint", "left_ankle_pitch_joint", "left_ankle_roll_joint",
    "right_hip_pitch_joint", "right_hip_roll_joint", "right_hip_yaw_joint",
    "right_knee_joint", "right_ankle_pitch_joint", "right_ankle_roll_joint",
]

class G1StandEnv(gym.Env):
    def __init__(self, urdf_path, render=False):
        super().__init__()
        self.urdf_path = urdf_path
        self.client = p.connect(p.GUI if render else p.DIRECT)
        p.setAdditionalSearchPath(pybullet_data.getDataPath())

        self.robot = None
        self.joint_ids = []
        self.max_steps = 5000
        self.step_count = 0

        n = len(LEG_JOINTS)
        self.action_space = spaces.Box(low=-1.0, high=1.0, shape=(n,), dtype=np.float32)
        obs_dim = n * 2 + 3  # joint angles + joint speeds + torso roll/pitch/height
        self.observation_space = spaces.Box(low=-np.inf, high=np.inf, shape=(obs_dim,), dtype=np.float32)

    def reset(self, seed=None, options=None):
        super().reset(seed=seed) # seed: to ensure reproducibility of PRNG through np_random
        p.resetSimulation(self.client)
        p.setGravity(0, 0, -9.81)
        p.setTimeStep(1 / 240)
        p.loadURDF("plane.urdf")
        self.robot = p.loadURDF(self.urdf_path, basePosition=[0, 0, 0.8])

        name_to_id = {}
        for i in range(p.getNumJoints(self.robot)):
            info = p.getJointInfo(self.robot, i)
            name_to_id[info[1].decode()] = i
        self.joint_ids = [name_to_id[name] for name in LEG_JOINTS]

        for jid in self.joint_ids:
            noise = self.np_random.uniform(-0.05, 0.05)      # Add small random noise to the initial joint positions.
            p.resetJointState(self.robot, jid, targetValue=noise) # Reset joint state with noise -not the same value each time-, not zero as before.

        self.step_count = 0
        return self._get_obs(), {}

    def step(self, action):
        for jid, a in zip(self.joint_ids, action):
            p.setJointMotorControl2(self.robot, jid, p.POSITION_CONTROL, targetPosition=float(a) * 0.5, force=80)
        p.stepSimulation()
        self.step_count += 1

        obs = self._get_obs()
        pos, _ = p.getBasePositionAndOrientation(self.robot)
        fell = pos[2] < 0.5

        # sum(1²×12) = 12, ×0.01 = 0.12 → reward = 0.88 (real penalty)/ sum(0.1²×12) = 0.12, ×0.01 = 0.0012 → reward ≈ 0.999 (almost no penalty)
        action_penalty = np.sum(np.square(action)) * 0.01
        reward = -10.0 if fell else (1.0 - action_penalty)
        terminated = fell
        truncated = self.step_count >= self.max_steps

        return obs, reward, terminated, truncated, {}

    def _get_obs(self):
        joint_pos, joint_vel = [], []
        for jid in self.joint_ids:
            js = p.getJointState(self.robot, jid)
            joint_pos.append(js[0])
            joint_vel.append(js[1])
        pos, orn = p.getBasePositionAndOrientation(self.robot)
        roll, pitch, _ = p.getEulerFromQuaternion(orn)
        return np.array(joint_pos + joint_vel + [roll, pitch, pos[2]], dtype=np.float32)

    def close(self):
        p.disconnect(self.client)