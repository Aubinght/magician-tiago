import time
import os

class ExplorationManager:
    def __init__(self, movement_ctrl, camera_interface, perceiver):
        self.move = movement_ctrl
        self.cam = camera_interface
        self.perception = perceiver
        self.data_dir = "captured_data"
        
        if not os.path.exists(self.data_dir):
            os.makedirs(self.data_dir)

    def explore_step(self, step_id):
        """
        Executes one step of exploration: Move -> Perception.
        """
        print(f"--- Exploration Step {step_id} ---")
        
        # 1. Capture Data
        filename = os.path.join(self.data_dir, f"frame_{step_id:04d}.jpg")
        if self.cam.capture_image(filename):
            # 2. Process Data
            self.perception.process_image(filename)
        else:
            print("Skipping processing due to capture failure.")

        # 3. Move to next viewpoint (Simple logic for now: Turn and Move)
        # In a real scenario, this would be determined by the map/frontier.
        print("Moving to next viewpoint...")
        self.move.turn(speed=0.5, duration=1.0) # Turn 30ish degrees
        # self.move.forward(speed=0.2, duration=1.0) # Move forward a bit? Maybe risky without obstacle avoidance loop here.
        
        time.sleep(1.0) # Wait for stability

    def run_routine(self, steps=5):
        try:
            for i in range(steps):
                self.explore_step(i)
            print("Exploration routine finished.")
            self.perception.save_model()
        except KeyboardInterrupt:
            print("Exploration stopped by user.")
