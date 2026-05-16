"""
Test doubles pour l'intégration MAGICIAN-TIAGo.

Ces classes remplacent les composants matériels (robot, SSH) lors des dry runs
et tests automatisés.  Elles implémentent la même interface que les composants
réels mais sans aucune dépendance réseau ou ROS.

Classes
-------
FakeNavigationBridge
    Remplace MagicianTiagoBridge.  Simule toujours une navigation réussie,
    log le goal qui aurait été exécuté, et expose last_goal comme le vrai bridge.

Usage
-----
    from tiago_integration.testing import FakeNavigationBridge
    from tiago_integration.capture_provider import ScanLogCaptureProvider

    bridge     = FakeNavigationBridge()
    capture_fn = ScanLogCaptureProvider('output_scan/13_05_20h40/scan_log.json')

    # Passer à compute_magician_trajectory_tiago :
    results = compute_magician_trajectory_tiago(
        ...,
        bridge=bridge,
        capture_fn=capture_fn,
        ...
    )
"""

from __future__ import annotations

from typing import Optional, Tuple

from tiago_commandes.magician_bridge import (
    TiagoGoal,
    magician_goal_to_tiago,
    AXIS_CONVENTION,
)


class FakeNavigationBridge:
    """
    Remplaçant de MagicianTiagoBridge pour les dry runs.

    N'envoie aucune commande réseau.  Retourne toujours True depuis
    execute_goal() et renseigne last_goal exactement comme le vrai bridge,
    ce que capture_fn peut utiliser pour connaître le head_tilt commandé.

    Args
    ----
    axis_convention : Convention d'axes pour la conversion Maillon 2
                      ('ZX' par défaut, comme le vrai bridge).
    succeed         : Si False, execute_goal() retourne toujours False (pour
                      tester le comportement de la boucle en cas d'échec).

    Attributs
    ---------
    last_goal    : Dernier TiagoGoal "exécuté" (None avant le premier appel).
    call_count   : Nombre de fois qu'execute_goal() a été appelé.
    goals_history: Liste de tous les TiagoGoal "exécutés", dans l'ordre.
    """

    def __init__(
        self,
        axis_convention: str = AXIS_CONVENTION,
        succeed: bool = True,
    ) -> None:
        self._axis_convention = axis_convention
        self._succeed = succeed
        self.last_goal: Optional[TiagoGoal] = None
        self.call_count: int = 0
        self.goals_history: list[TiagoGoal] = []

    # ------------------------------------------------------------------
    # Interface identique à MagicianTiagoBridge
    # ------------------------------------------------------------------

    def convert_goal(
        self,
        magician_pose: Tuple[float, float, float, float, float],
    ) -> TiagoGoal:
        """
        Convertit une pose MAGICIAN en commandes TIAGo (pur calcul, sans I/O).
        Identique à MagicianTiagoBridge.convert_goal().
        """
        return magician_goal_to_tiago(magician_pose, self._axis_convention)

    def execute_goal(
        self,
        magician_pose: Tuple[float, float, float, float, float],
        set_head: bool = True,
    ) -> bool:
        """
        Simule l'exécution d'un goal MAGICIAN.

        Calcule et stocke le TiagoGoal correspondant (accessible via last_goal
        et goals_history) mais n'envoie aucune commande au robot.

        Returns
        -------
        self._succeed (True par défaut).
        """
        goal = self.convert_goal(magician_pose)
        self.last_goal = goal
        self.call_count += 1
        self.goals_history.append(goal)

        status = "SUCCESS" if self._succeed else "FAILURE"
        print(
            f"[FakeNavigationBridge] #{self.call_count} {status} — "
            f"Would navigate to {goal}"
        )
        return self._succeed
