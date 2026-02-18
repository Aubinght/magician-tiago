from tiago_controller.client import TiagoClient
from tiago_controller.exploration.movement import MovementController
from tiago_controller.perception.camera import CameraInterface
from tiago_controller.perception.perception import SceneReconstructor
from tiago_controller.exploration.exploration import ExplorationManager
import getpass

def main():
    # Load password from file if it exists (dev convenience)
    password = None
    try:
        with open("password.txt", "r") as f:
            password = f.read().strip()
    except FileNotFoundError:
        pass
        
    HOSTNAME = '10.68.0.1'
    USERNAME = 'pal'
    
    if not password:
        password = getpass.getpass(prompt=f"Password for {USERNAME}@{HOSTNAME}: ")
        
    client = TiagoClient(hostname=HOSTNAME, username=USERNAME, password=password)
    
    if client.connect():
        # Initialize modules
        move_ctrl = MovementController(client)
        cam_ctrl = CameraInterface(client)
        perceiver = SceneReconstructor()
        explorer = ExplorationManager(move_ctrl, cam_ctrl, perceiver)
        
        try:
            while True:
                cmd = input("Tiago> ").strip()
                parts = cmd.split()
                if not parts: continue
                
                action = parts[0]
                
                if action == 'exit':
                    break
                elif action == 'explore':
                    steps = int(parts[1]) if len(parts) > 1 else 3
                    explorer.run_routine(steps)
                elif action == 'snap':
                    cam_ctrl.capture_image("snapshot.jpg")
                elif action == 'snap_rgbd':
                    cam_ctrl.capture_rgbd("snapshot")
                elif action == 'forward':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0 
                    move_ctrl.forward(duration=dist)
                elif action == 'back':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0
                    move_ctrl.backward(duration=dist)
                elif action == 'turn':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0
                    move_ctrl.turn(duration=dist)
                else:
                    print("Commands: explore [steps], snap, snap_rgbd, forward [s], back [s], turn [s], exit")
        finally:
            client.disconnect()

if __name__ == "__main__":
    main()

