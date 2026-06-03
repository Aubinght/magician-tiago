"""
Client pour le serveur d'inférence map-anything (tools/mapanything_server.py).

MapAnythingClient  — gère le sous-processus serveur et envoie les requêtes.
MapAnythingCaptureFnWrapper — enveloppe n'importe quel capture_fn pour
    remplacer automatiquement la depth Astra par la depth map-anything
    après chaque capture.

Usage dans run_real.py / run_dry_run.py :

    from tiago_integration.mapanything_client import (
        MapAnythingClient, MapAnythingCaptureFnWrapper
    )

    ma_client = MapAnythingClient()
    ma_client.start()   # charge le modèle (~60s)
    capture_fn = MapAnythingCaptureFnWrapper(capture_fn, ma_client, tmp_dir)
    ...
    ma_client.stop()
"""

from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional


# ── Chemins par défaut ────────────────────────────────────────────────────────

_SERVER_SCRIPT = str(Path(__file__).parent.parent / "tools" / "mapanything_server.py")

# Interpréteur Python dans l'env mapanything (Linux tiago-Alienware-m15)
DEFAULT_MA_PYTHON = "/home/tiago/miniforge/envs/mapanything/bin/python"


# =============================================================================
# MapAnythingClient
# =============================================================================

class MapAnythingClient:
    """
    Gère le sous-processus mapanything_server.py.

    Protocole stdin/stdout :
      - start() : lance le sous-processus, attend "READY\n"
      - infer()  : envoie une requête, attend "DONE\n"
      - stop()   : ferme stdin → le serveur s'arrête proprement

    Les logs du serveur (scale, anchors, erreurs) arrivent sur stderr du
    processus courant (visibles dans le terminal).

    Args
    ----
    server_python    : Chemin vers l'interpréteur Python de l'env mapanything.
    startup_timeout  : Secondes d'attente max pour que le modèle charge.
    """

    def __init__(
        self,
        server_python: str = DEFAULT_MA_PYTHON,
        startup_timeout: float = 180.0,
    ) -> None:
        self._python          = server_python
        self._startup_timeout = startup_timeout
        self._proc: Optional[subprocess.Popen] = None

    # ── Cycle de vie ─────────────────────────────────────────────────────────

    def start(self) -> None:
        """Lance le serveur et attend qu'il soit prêt (modèle chargé)."""
        if not os.path.exists(self._python):
            raise FileNotFoundError(
                f"Interpréteur mapanything introuvable : {self._python}\n"
                "Vérifier que l'env conda 'mapanything' est installé."
            )
        if not os.path.exists(_SERVER_SCRIPT):
            raise FileNotFoundError(
                f"Script serveur introuvable : {_SERVER_SCRIPT}"
            )

        print(f"[MapAnythingClient] Lancement serveur ({self._python})…")
        self._proc = subprocess.Popen(
            [self._python, _SERVER_SCRIPT],
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=sys.stderr,   # logs serveur → terminal
            text=True,
            bufsize=1,           # line-buffered
        )

        # Attendre "READY"
        deadline = time.time() + self._startup_timeout
        while time.time() < deadline:
            if self._proc.poll() is not None:
                raise RuntimeError(
                    f"[MapAnythingClient] Serveur mort pendant le démarrage "
                    f"(code {self._proc.returncode})"
                )
            line = self._proc.stdout.readline()
            if line.strip() == "READY":
                print("[MapAnythingClient] Serveur prêt.")
                return
        raise TimeoutError(
            f"[MapAnythingClient] Serveur non prêt après {self._startup_timeout}s"
        )

    def stop(self) -> None:
        """Arrêt propre : ferme stdin → le serveur sort de sa boucle for."""
        if self._proc is None:
            return
        try:
            self._proc.stdin.close()
            self._proc.wait(timeout=15)
        except Exception:
            self._proc.kill()
        print("[MapAnythingClient] Serveur arrêté.")
        self._proc = None

    # ── Inférence ─────────────────────────────────────────────────────────────

    def infer(
        self,
        rgb_path: str,
        astra_depth_path: str,
        out_depth_path: str,
    ) -> str:
        """
        Lance l'inférence map-anything RGB-only sur une frame.

        Le serveur lit rgb_path + astra_depth_path, estime le scale via les
        pixels Astra valides hors barre IR, et sauvegarde la depth scalée
        en uint16 mm (640×480) dans out_depth_path.

        Returns
        -------
        out_depth_path  (chemin de la depth PNG produite)

        Raises
        ------
        RuntimeError si le serveur n'est pas en cours ou répond "ERROR:…"
        """
        if self._proc is None or self._proc.poll() is not None:
            raise RuntimeError(
                "[MapAnythingClient] Serveur non disponible (pas démarré ou mort)."
            )

        request = f"{rgb_path}\t{astra_depth_path}\t{out_depth_path}\n"
        self._proc.stdin.write(request)
        self._proc.stdin.flush()

        response = self._proc.stdout.readline().strip()
        if response == "DONE":
            return out_depth_path
        raise RuntimeError(
            f"[MapAnythingClient] Erreur serveur : {response}"
        )

    def __enter__(self):
        self.start()
        return self

    def __exit__(self, *_):
        self.stop()


# =============================================================================
# MapAnythingCaptureFnWrapper
# =============================================================================

class MapAnythingCaptureFnWrapper:
    """
    Enveloppe n'importe quel capture_fn pour remplacer la depth Astra
    par une depth map-anything RGB-only après chaque capture.

    Flow par appel :
        1. inner(head_tilt_rad) → CaptureResult avec depth_path Astra
        2. MapAnythingClient.infer(rgb, astra_depth, out_depth) → depth MA
        3. Retourne CaptureResult avec depth_path remplacé par la depth MA

    Si l'inférence échoue (ex : serveur mort), la depth Astra originale est
    conservée et un avertissement est affiché — le run continue sans crash.

    Les attributs de inner sont accessibles via __getattr__ (ex : _entries
    de _LoggingCaptureFn, nécessaire pour les stats dans run_real.py).

    Args
    ----
    inner    : Callable CaptureFn à envelopper.
    client   : MapAnythingClient déjà démarré.
    tmp_dir  : Répertoire où stocker les depth PNGs map-anything.
               Créé automatiquement.
    """

    def __init__(
        self,
        inner,
        client: MapAnythingClient,
        tmp_dir: str,
    ) -> None:
        self._inner   = inner
        self._client  = client
        self._tmp_dir = tmp_dir
        self._counter = 0
        os.makedirs(tmp_dir, exist_ok=True)

    def __call__(self, head_tilt_rad=None):
        result = self._inner(head_tilt_rad=head_tilt_rad)
        if result is None:
            return None

        out_depth = os.path.join(
            self._tmp_dir, f"ma_depth_{self._counter:04d}.png"
        )
        self._counter += 1

        try:
            self._client.infer(
                result["rgb_path"],
                result["depth_path"],
                out_depth,
            )
            result = dict(result)
            result["depth_path"] = out_depth
        except Exception as e:
            print(
                f"[MapAnythingCaptureFnWrapper] Inférence échouée, "
                f"depth Astra conservée : {e}"
            )

        return result

    def __getattr__(self, name: str):
        # Proxy pour accéder aux attributs du wrapper interne (ex : _entries).
        # __getattr__ est appelé uniquement si l'attribut n'existe pas sur self.
        return getattr(self._inner, name)
