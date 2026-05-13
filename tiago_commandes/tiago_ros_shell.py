#!/usr/bin/env python3
"""
tiago_ros_shell.py — Shell interactif ROS pour inspecter et contrôler TIAGo via SSH.

Objectif : s'affranchir des limitations imposées par les services autonomes PAL
(head manager, base safety, face tracking…) sans avoir à modifier room_scan_manual.py.

Usage :
    python tiago_commandes/tiago_ros_shell.py [--host 10.68.0.1] [--user pal]

Commandes disponibles : voir 'help' dans le shell.
"""

import sys
import os
import argparse
import getpass
import shlex

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
sys.path.insert(0, os.path.dirname(_HERE))

from telecommande.client import TiagoClient


# ---------------------------------------------------------------------------
# Exécution distante avec timeout
# ---------------------------------------------------------------------------

def run(client: TiagoClient, cmd: str, timeout: int = 10) -> str:
    """Exécute cmd sur le robot et retourne stdout+stderr fusionnés."""
    out, err = client.execute_command(f"timeout {timeout} bash -c {shlex.quote(cmd)} 2>&1")
    return (out or "").strip()


# ---------------------------------------------------------------------------
# Commandes de listing
# ---------------------------------------------------------------------------

def cmd_services(client, args):
    filt = args[0] if args else ""
    base = "rosservice list 2>/dev/null"
    cmd  = f"{base} | grep -i {shlex.quote(filt)}" if filt else base
    return run(client, cmd)


def cmd_topics(client, args):
    filt = args[0] if args else ""
    base = "rostopic list 2>/dev/null"
    cmd  = f"{base} | grep -i {shlex.quote(filt)}" if filt else base
    return run(client, cmd)


def cmd_nodes(client, args):
    filt = args[0] if args else ""
    base = "rosnode list 2>/dev/null"
    cmd  = f"{base} | grep -i {shlex.quote(filt)}" if filt else base
    return run(client, cmd)


def cmd_params(client, args):
    filt = args[0] if args else ""
    base = "rosparam list 2>/dev/null"
    cmd  = f"{base} | grep -i {shlex.quote(filt)}" if filt else base
    return run(client, cmd)


# ---------------------------------------------------------------------------
# Commandes info
# ---------------------------------------------------------------------------

def cmd_info(client, args):
    if len(args) < 2:
        return "Usage: info <node|service|topic|param> <name>"
    kind, name = args[0].lower(), args[1]
    dispatch = {
        "node":    f"rosnode info {shlex.quote(name)} 2>&1",
        "service": f"rosservice info {shlex.quote(name)} 2>&1",
        "topic":   f"rostopic info {shlex.quote(name)} 2>&1",
        "param":   f"rosparam get {shlex.quote(name)} 2>&1",
    }
    if kind not in dispatch:
        return f"Type inconnu : '{kind}'. Utilise node, service, topic ou param."
    return run(client, dispatch[kind])


def cmd_type(client, args):
    if not args:
        return "Usage: type <service_or_topic>"
    name = args[0]
    # Essaie service puis topic
    out = run(client, f"rosservice type {shlex.quote(name)} 2>/dev/null")
    if not out:
        out = run(client, f"rostopic type {shlex.quote(name)} 2>/dev/null")
    return out or "(aucun résultat)"


# ---------------------------------------------------------------------------
# Commandes d'action
# ---------------------------------------------------------------------------

def cmd_call(client, args):
    if not args:
        return "Usage: call <service> [args_json]"
    name     = args[0]
    svc_args = args[1] if len(args) > 1 else "{}"
    return run(client, f"rosservice call {shlex.quote(name)} {shlex.quote(svc_args)} 2>&1", timeout=8)


def cmd_echo(client, args):
    if not args:
        return "Usage: echo <topic>"
    return run(client, f"rostopic echo {shlex.quote(args[0])} -n 1 2>&1", timeout=8)


def cmd_hz(client, args):
    if not args:
        return "Usage: hz <topic>"
    return run(client, f"timeout 4 rostopic hz {shlex.quote(args[0])} 2>&1", timeout=6)


def cmd_get_param(client, args):
    if not args:
        return "Usage: get <param>"
    return run(client, f"rosparam get {shlex.quote(args[0])} 2>&1")


def cmd_set_param(client, args):
    if len(args) < 2:
        return "Usage: set <param> <value>"
    return run(client, f"rosparam set {shlex.quote(args[0])} {shlex.quote(args[1])} 2>&1")


# ---------------------------------------------------------------------------
# Raccourcis investigation PAL
# ---------------------------------------------------------------------------

_INVESTIGATION_FILTERS = {
    "gaze":   ["gaze", "head", "neck"],
    "head":   ["head", "gaze", "neck", "manager"],
    "safety": ["safety", "collision", "obstacle", "emergency"],
    "face":   ["face", "person", "mediapipe", "tracking"],
    "move":   ["move_base", "navigation", "planner", "costmap"],
    "pal":    ["pal_"],
}

def cmd_investigate(client, args, key):
    """Lance une investigation multi-filtres sur services + nœuds."""
    filters = _INVESTIGATION_FILTERS.get(key, [key])
    pattern = "|".join(filters)
    results = []
    for kind, ros_cmd in [("SERVICES", "rosservice list"), ("NODES", "rosnode list"), ("TOPICS", "rostopic list")]:
        out = run(client, f"{ros_cmd} 2>/dev/null | grep -iE {shlex.quote(pattern)}")
        if out:
            results.append(f"=== {kind} ===\n{out}")
    return "\n\n".join(results) if results else f"(rien trouvé pour: {pattern})"


def cmd_sh(client, args):
    if not args:
        return "Usage: sh <commande shell>"
    cmd = " ".join(args)
    return run(client, cmd, timeout=30)


# ---------------------------------------------------------------------------
# REPL
# ---------------------------------------------------------------------------

_HELP = """
Commandes de listing :
  services [filtre]          — rosservice list [| grep filtre]
  topics   [filtre]          — rostopic list   [| grep filtre]
  nodes    [filtre]          — rosnode list    [| grep filtre]
  params   [filtre]          — rosparam list   [| grep filtre]

Commandes d'info :
  info node    <name>        — rosnode info
  info service <name>        — rosservice info
  info topic   <name>        — rostopic info
  info param   <name>        — rosparam get
  type  <name>               — type d'un service ou topic

Commandes d'action :
  call  <service> [args]     — rosservice call <service> ["{...}"]
  echo  <topic>              — rostopic echo -n 1
  hz    <topic>              — rostopic hz (4 s)
  get   <param>              — rosparam get
  set   <param> <val>        — rosparam set

Raccourcis d'investigation PAL :
  gaze                       — services + nodes liés au gaze/head/neck
  head                       — idem (alias)
  safety                     — services + nodes liés à la sécurité
  face                       — services + nodes liés au face tracking
  move                       — services + nodes liés à la navigation
  pal                        — tous les services/nodes PAL

Freestyle :
  sh <cmd>                   — exécute n'importe quelle commande shell sur le robot

  help                       — cette aide
  quit / exit                — quitter
"""


def run_repl(client: TiagoClient) -> None:
    print(_HELP)
    print("  TIAGo connecté. Tape 'help' pour l'aide, 'quit' pour sortir.")
    print()

    while True:
        try:
            line = input("ros> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break

        parts = line.split()
        if not parts:
            continue
        cmd  = parts[0].lower()
        args = parts[1:]

        if cmd in ("quit", "exit"):
            break
        elif cmd == "help":
            print(_HELP)
        elif cmd == "services":
            print(cmd_services(client, args) or "(aucun service trouvé)")
        elif cmd == "topics":
            print(cmd_topics(client, args) or "(aucun topic trouvé)")
        elif cmd == "nodes":
            print(cmd_nodes(client, args) or "(aucun nœud trouvé)")
        elif cmd == "params":
            print(cmd_params(client, args) or "(aucun paramètre trouvé)")
        elif cmd == "info":
            print(cmd_info(client, args))
        elif cmd == "type":
            print(cmd_type(client, args))
        elif cmd == "call":
            print(cmd_call(client, args))
        elif cmd == "echo":
            print(cmd_echo(client, args))
        elif cmd == "hz":
            print(cmd_hz(client, args))
        elif cmd == "get":
            print(cmd_get_param(client, args))
        elif cmd == "set":
            print(cmd_set_param(client, args))
        elif cmd == "sh":
            print(cmd_sh(client, args))
        elif cmd in _INVESTIGATION_FILTERS:
            print(cmd_investigate(client, args, cmd))
        else:
            print(f"  Commande inconnue : '{cmd}'. Tape 'help'.")

        print()


# ---------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="Shell ROS interactif pour TIAGo")
    parser.add_argument("--host", default="10.68.0.1")
    parser.add_argument("--user", default="pal")
    args = parser.parse_args()

    password = None
    pw_file = os.path.join(_HERE, "password.txt")
    if os.path.exists(pw_file):
        with open(pw_file) as f:
            password = f.read().strip()
    if not password:
        password = getpass.getpass(f"Password for {args.user}@{args.host}: ")

    client = TiagoClient(hostname=args.host, username=args.user, password=password)
    if not client.connect():
        sys.exit(1)

    try:
        run_repl(client)
    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
