import paramiko
import os

class TiagoClient:
    def __init__(self, hostname='10.68.0.1', username='pal', password=None):
        self.hostname = hostname
        self.username = username
        self.password = password
        self.client = None
        self.sftp = None

    def connect(self):
        """Establishes SSH and SFTP connection."""
        self.client = paramiko.SSHClient()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            print(f"Connecting to {self.hostname}...")
            self.client.connect(self.hostname, username=self.username, password=self.password)
            self.sftp = self.client.open_sftp()
            print("Connected successfully.")
            return True
        except Exception as e:
            print(f"Failed to connect: {e}")
            return False

    def execute_command(self, command):
        """Executes a command with ROS environment sourced."""
        if not self.client:
            return None, "Not connected"
            
        # Source ROS setup
        full_command = f"source /opt/ros/noetic/setup.bash || source /opt/ros/melodic/setup.bash || source /opt/ros/kinetic/setup.bash; {command}"
        
        print(f"Executing: {command}")
        stdin, stdout, stderr = self.client.exec_command(full_command)
        exit_status = stdout.channel.recv_exit_status()
        
        return stdout.read().decode().strip(), stderr.read().decode().strip()

    def disconnect(self):
        if self.sftp: self.sftp.close()
        if self.client: self.client.close()
        print("Disconnected.")
