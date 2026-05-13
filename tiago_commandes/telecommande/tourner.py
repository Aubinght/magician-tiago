import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.move_base import move

def turn(client, speed=0.3, duration=1.0):
    move(client, 0, speed, duration)

if __name__ == "__main__":
    from telecommande.utils import get_client_and_modules
    client = get_client_and_modules()
    try:
        duration = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
        print(f"Tourne pendant {duration} secondes...")
        turn(client, duration=duration)
    finally:
        client.disconnect()
