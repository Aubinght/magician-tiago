# Capture FK — Analyse de la translation avec head tilt

> Archivé depuis NOTES.md § 8 (2026-05-21). Convention head tilt + workaround → NOTES.md.

## Translation FK avec head tilt — RÉÉVALUÉ 2026-05-21

Expérimentation 2026-05-19 sur position fixe, yaw=0° :
- tilt=+40° : position caméra x=0.145 m ; tilt=0° : x=0.242 m → décalage ~10 cm en X

**Analyse géométrique (2026-05-21) :** à partir des 86 frames du scan 20/05_18h33, en comparant les paires de frames à même position base avec tilt différent :
- ΔZ(tilt=+30°) = +3.7 cm, ΔZ(tilt=−30°) = −5.7 cm (mesures cohérentes sur ~10 paires)
- Résolution du système → axe head_2_joint à **9.4 cm devant** et **7.5 cm sous** la caméra
- Prédiction géométrique pour tilt=+30° : Δforward=5.0 cm, Δup=3.7 cm → **correspond aux observations**
- Prédiction pour tilt=+40° : Δforward≈7 cm (pas 2-3 cm comme estimé initialement)

**Conclusion :** le FK semble **géométriquement correct** — la caméra se déplace physiquement quand la tête tourne autour d'un axe décalé de 9-10 cm. La "translation excessive" initialement supposée était une mauvaise estimation des valeurs attendues. Le TSDF reçoit la vraie pose 6DOF à chaque frame et devrait correctement merger les frames avec et sans tilt.

L'expérience des 10 cm (2026-05-19) incluait peut-être un drift AMCL entre les deux captures (navigations distinctes). À re-vérifier sur position fixe + captures tilt=0°/30°/−30° sans navigation intermédiaire.
