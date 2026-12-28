"""Bandeja con la campana puesta, sola, para apoyar en el mostrador del comedor: b3/bin/python pipeline/campana_sola.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, pepa_3d as P3
s, c = P3.V.escena(460, 330, 330 / 262, .42, 24); c.location = (0, -16 * math.cos(.09), .42 + 16 * math.sin(.09)); c.rotation_euler = (math.pi / 2 - .09, 0, 0); P3.bandeja(); o = P3.campana(); o.location = P3.Bl((0, .05, 0)); s.render.filepath = P3.V.TMP + 'c.png'; bpy.ops.render.render(write_still=True)
from PIL import Image
im = Image.open(P3.V.TMP + 'c.png').crop(Image.open(P3.V.TMP + 'c.png').getbbox()); im.resize((im.width // 2, im.height // 2), Image.LANCZOS).save(P3.R + 'assets/anim/campana_mostrador.png'); print(im.size)
