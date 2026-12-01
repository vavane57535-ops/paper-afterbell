# S01 — the title over the school (the server) at dusk.
import sys; sys.path.insert(0, '/home/claude/work/film30/tools')
from stage import *
set3d('cour', cx=240)
music('battle_exciting_trailer', 0, 420, db=-14, fade_in=4, fade_out=60)
amb('amb_school_playground', 0, 420, db=-26)
shot(0, 420, center=(240, 120), zoom=(1.0, 1.25), yaw=(-50, 8), height=(220, 70), dist=(760, 520), ease='smooth')
static(0, 8, ramp=0)
overlay(70, 300, hdp('title'), x=0.5, y=0.47, w=1.0, pop=True, fadeIn=10, fadeOut=20)
sfx('comedy_braam', 70, -6); flash(70, 6, '#ffffff', 0.7); shake(70, 14, 3)
sfx('glitch', 250, -10); glitch(250, 6, 0.4)
fx('fade', 395, 25, mode='out', color='#000000')
save('s01_title', 420)
