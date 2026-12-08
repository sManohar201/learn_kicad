from course import *  # noqa: F403
from build_level_07 import build_hub

# Same circuit as Level 7 - the lesson is the 4-layer stackup, not new parts.
with Level(8, "level_08_hub_4layer", "Level 8 - USB 2.0 hub on 4 layers",
           ["Same circuit as Level 7, new board: SIG / GND / PWR / SIG",
            "Lesson: stackup, solid reference planes, never route a pair over a plane split"]) as s:
    build_hub(s)
