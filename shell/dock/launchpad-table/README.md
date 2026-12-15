# Launchpad 'table and cloth' — preview lab (R1LP, 2026-12-15)
Design previews for review 2, not the shipped effect. `art.py` (code-drawn stones/felt/placeholder wood, Breeze
icons) → `render.py` (offscreen QtQuick, software) renders `Scene.qml` + `physics.js` to GIF/WebP/strip + frame ms.

    QT_QPA_PLATFORM=offscreen python3 art.py ~/.cache/R1LP/assets
    python3 render.py ~/.cache/R1LP/assets ~/.cache/R1LP/out A-green --felt green --entry cloth   # --entry dock, --slow 4

`physics.js`: Coulomb friction stones on a moving cloth, disc collisions, end layout hit by shooting (no hand
animation). Scene.qml/physics.js are plain QtQuick/JS so they can move into macdock's qml/launchpad/.
The wood is a neutral PLACEHOLDER: the user picks the wood in R1L2's lab.
