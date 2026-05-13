import sys
import os
import time
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.prendre_photo import capture_image
from telecommande.perception import process_image, save_model
from telecommande.tourner import turn

def explore_step(client, step_id, data_dir="captured_data"):
    """
    Executes one step of exploration: Move -> Perception.
    """
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)
        
    print(f"--- Exploration Step {step_id} ---")
    
    filename = os.path.join(data_dir, f"frame_{step_id:04d}.jpg")
    if capture_image(client, filename):
        process_image(filename)
    else:
        print("Skipping processing due to capture failure.")

    print("Moving to next viewpoint...")
    turn(client, speed=0.5, duration=1.0) # Turn 30ish degrees
    time.sleep(1.0) # Wait for stability

def run_routine(client, steps=5):
    try:
        for i in range(steps):
            explore_step(client, i)
        print("Exploration routine finished.")
        save_model()
    except KeyboardInterrupt:
        print("Exploration stopped by user.")

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        steps = int(sys.argv[1]) if len(sys.argv) > 1 else 3
        print(f"Exploration pour {steps} etapes...")
        run_routine(client, steps)
    finally:
        client.disconnect()
