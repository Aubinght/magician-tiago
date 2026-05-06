from tiago_controller.client import TiagoClient
from tiago_controller.exploration.movement import MovementController
from tiago_controller.perception.camera import CameraInterface
from tiago_controller.perception.perception import SceneReconstructor
from tiago_controller.exploration.exploration import ExplorationManager
import getpass
import sys
import os

def get_client_and_modules():
    password = None
    try:
        with open(os.path.join(os.path.dirname(__file__), "..", "password.txt"), "r") as f:
            password = f.read().strip()
    except FileNotFoundError:
        pass
        
    HOSTNAME = '10.68.0.1'
    USERNAME = 'pal'
    
    if not password:
        password = getpass.getpass(prompt=f"Password for {USERNAME}@{HOSTNAME}: ")
        
    client = TiagoClient(hostname=HOSTNAME, username=USERNAME, password=password)
    
    if not client.connect():
        print("Failed to connect.")
        sys.exit(1)
        
    move_ctrl = MovementController(client)
    cam_ctrl = CameraInterface(client)
    perceiver = SceneReconstructor()
    explorer = ExplorationManager(move_ctrl, cam_ctrl, perceiver)
    
    return client, move_ctrl, cam_ctrl, perceiver, explorer
