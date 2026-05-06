#!/usr/bin/env python3
import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), ".."))

from telecommande.utils import get_client_and_modules

def main():
    client, _, _, _, explorer = get_client_and_modules()
    try:
        steps = int(sys.argv[1]) if len(sys.argv) > 1 else 3
        print(f"Exploration pour {steps} etapes...")
        explorer.run_routine(steps)
    finally:
        client.disconnect()

if __name__ == "__main__":
    main()
