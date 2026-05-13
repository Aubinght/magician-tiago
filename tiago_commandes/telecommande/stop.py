import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.move_base import move

def stop(client):
    move(client, 0, 0, 0)

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        print("Stop...")
        stop(client)
    finally:
        client.disconnect()
