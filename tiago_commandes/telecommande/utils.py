from telecommande.client import TiagoClient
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
        
    return client
