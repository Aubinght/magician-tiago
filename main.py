from tiago_controller.client import TiagoClient
from tiago_controller.movement import MovementController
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
        
        try:
            while True:
                cmd = input("Tiago> ").strip()
                parts = cmd.split()
                if not parts: continue
                
                action = parts[0]
                
                if action == 'exit':
                    break
                elif action == 'forward':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0 # time in seconds
                    print(f"Moving forward for {dist}s")
                    move_ctrl.forward(duration=dist)
                elif action == 'back':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0
                    print(f"Moving backward for {dist}s")
                    move_ctrl.backward(duration=dist)
                elif action == 'turn':
                    dist = float(parts[1]) if len(parts) > 1 else 1.0
                    print(f"Turning for {dist}s")
                    move_ctrl.turn(duration=dist)
                elif action == 'topics':
                    out, err = client.execute_command("rostopic list")
                    print(out)
                else:
                    print("Commands: forward [s], back [s], turn [s], topics, exit")
        finally:
            client.disconnect()

if __name__ == "__main__":
    main()
