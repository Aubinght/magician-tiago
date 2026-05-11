#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.utils import get_client_and_modules

def main():
    client, _, cam_ctrl, _, _ = get_client_and_modules()
    try:
        filename = sys.argv[1] if len(sys.argv) > 1 else "snapshot.jpg"
        print(f"Prise de photo : {filename}...")
        cam_ctrl.capture_image(filename)
    finally:
        client.disconnect()

if __name__ == "__main__":
    main()
