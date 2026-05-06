#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.utils import get_client_and_modules

def main():
    client, move_ctrl, _, _, _ = get_client_and_modules()
    try:
        duration = float(sys.argv[1]) if len(sys.argv) > 1 else 1.0
        print(f"Recule pendant {duration} secondes...")
        move_ctrl.backward(duration=duration)
    finally:
        client.disconnect()

if __name__ == "__main__":
    main()
