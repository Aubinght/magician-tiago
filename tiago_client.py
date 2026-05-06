import paramiko
import time

class TiagoClient:
    def __init__(self, hostname='10.68.0.1', username='pal', password=None):
        self.hostname = hostname
        self.username = username
        self.password = password
        self.client = None

    def connect(self):
        """Establishes SSH connection to the robot."""
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            print(f"Connecting to {self.hostname}...")
            self.client.connect(self.hostname, username=self.username, password=self.password)
            print("Connected successfully.")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False

    def execute_command(self, command):
        """Executes a shell command on the robot and returns output."""
        if not self.client:
            print("Not connected.")
            return None, None

        # Source ROS setup.bash before ensuring environment variables are set
        # Adjust path if different on specific robot (e.g. /opt/ros/melodic/setup.bash)
        # We try a few common ones or just rely on the user having it in .bashrc if we force interactive
        # But for non-interactive 'exec_command', we must source explicitly.
        # Let's try to source the global one.
        full_command = f"source /opt/ros/noetic/setup.bash 2>/dev/null || source /opt/ros/melodic/setup.bash 2>/dev/null || source /opt/ros/kinetic/setup.bash 2>/dev/null; {command}"
        
        print(f"Executing: {command}") # Print the clean command for user, run the full one
        stdin, stdout, stderr = self.client.exec_command(full_command)
        
        exit_status = stdout.channel.recv_exit_status()
        
        out = stdout.read().decode().strip()
        err = stderr.read().decode().strip()
        
        return out, err

    def disconnect(self):
        if self.client:
            self.client.close()
            print("Disconnected.")
            
    def list_topics(self):
        """Lists active ROS topics."""
        return self.execute_command("rostopic list")
    
    def get_robot_time(self):
        """Returns the robot system time."""
        return self.execute_command("date")

    def say(self, text):
        """Makes the robot speak the given text."""
        # TIAGo usually has a /tts goal or similar. 
        # For simplicity, let's try 'spd-say' first which works on most Linux, 
        # or fall back to a pal_tts topic if we knew it. 
        # 'rostopic pub /text_to_speech/goal ...' is complex to format in one line.
        # simpler: 'rosrun pal_tts_cfg tts_client <text>' if installed.
        # Let's try spd-say for a quick win or echo to a log.
        cmd = f"echo '{text}' | text2wave | aplay" # generic linux
        # OR better, if we want to be sure it's ros:
        # We will try to just list topics to verify environment first.
        return self.execute_command(f"echo '{text}'") # placeholder until we know the tts topic
