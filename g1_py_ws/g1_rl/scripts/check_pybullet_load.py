import os
import pybullet as p
import pybullet_data
import time


ASSETS_DIR = os.path.join(os.path.dirname(__file__), "..", "assets")
urdf_path = os.path.join(ASSETS_DIR, "g1_23dof_rev_1_0.urdf")

p.connect(p.GUI)
p.setAdditionalSearchPath(pybullet_data.getDataPath())
p.setGravity(0, 0, -9.81)
p.loadURDF("plane.urdf")

robot = p.loadURDF(urdf_path, basePosition=[0, 0, 1.0])

while True:
    p.stepSimulation()
    time.sleep(1/240)