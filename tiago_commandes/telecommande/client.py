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
            self.client.connect(self.hostname, username=self.username, password=self.password, timeout=10)
            
            # Paramétrer un "keepalive" réseau pour éviter le crash Errno 60 
            # quand le robot prend du temps à générer l'image (évite que le routeur ou l'OS tue la socket SSH)
            transport = self.client.get_transport()
            if transport:
                transport.set_keepalive(5)
                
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
            
        # Source ROS setup (ROS 2 Humble/Foxy first, then fallback to ROS 1)
        full_command = f"source /opt/ros/humble/setup.bash 2>/dev/null || source /opt/ros/foxy/setup.bash 2>/dev/null || source /opt/ros/galactic/setup.bash 2>/dev/null || source /opt/ros/noetic/setup.bash 2>/dev/null || source /opt/ros/melodic/setup.bash 2>/dev/null || source /opt/ros/kinetic/setup.bash 2>/dev/null; {command}"
        
        print(f"Executing: {command}")
        stdin, stdout, stderr = self.client.exec_command(full_command)
        exit_status = stdout.channel.recv_exit_status()
        
        return stdout.read().decode().strip(), stderr.read().decode().strip()

    def disconnect(self):
        if self.sftp: self.sftp.close()
        if self.client: self.client.close()
        print("Disconnected.")
