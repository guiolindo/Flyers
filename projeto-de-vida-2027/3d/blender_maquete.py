"""Projeto de Vida 2027 — maquete branca de arquiteto (a casa) sobre uma ROCHA de verdade, em cima da própria planta.
Luz de fim de tarde rasante, sombras reais, "2027" dourado no frontão. Gera o fundo da frente (A5 300 dpi)
e um JSON com a posição na imagem de cada pilar (para as anotações de arquiteto: Saúde, Família, Finanças, Vida com Deus).
uso: blender -b -P blender_maquete.py -- <planta.jpg> <anton.ttf> <saida_dir> [res%] [amostras]
"""
import json
import math
import os
import random
import sys

import bpy
import bmesh
import mathutils
from mathutils import noise, Vector
from bpy_extras.object_utils import world_to_camera_view

a = sys.argv[sys.argv.index("--") + 1:]
PLANTA, ANTON, OUT = a[0], a[1], a[2]
RES = int(a[3]) if len(a) > 3 else 100
SPP = int(a[4]) if len(a) > 4 else 128
random.seed(2027)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"
pr = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        pr.compute_device_type = dev
        pr.get_devices()
        if any(d.type == dev for d in pr.devices):
            for d in pr.devices:
                d.use = d.type == dev
            break
    except Exception:
        pass
scn.cycles.device = "GPU"
scn.cycles.samples = SPP
scn.cycles.use_denoising = True
scn.cycles.denoiser = "OPTIX"
scn.view_settings.view_transform = "AgX"
scn.view_settings.look = "AgX - Medium High Contrast"
scn.render.resolution_x, scn.render.resolution_y = 1754, 2480
scn.render.resolution_percentage = RES


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)


def mat(name, cor, rough, metal=0.0, sss=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(cor)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss
        b.inputs["Subsurface Radius"].default_value = (.4, .3, .25)
        b.inputs["Subsurface Scale"].default_value = .05
    return m


BRANCO = mat("maquete", "#EEE9E0", .62, sss=.08)
OURO = mat("ouro", "#E8B04E", .32, metal=.6)
# pedra: cor variando + relevo
PEDRA = bpy.data.materials.new("pedra")
PEDRA.use_nodes = True
nt = PEDRA.node_tree
b = nt.nodes["Principled BSDF"]
tc = nt.nodes.new("ShaderNodeTexCoord")
n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 1.2; n1.inputs["Detail"].default_value = 10
n2 = nt.nodes.new("ShaderNodeTexVoronoi"); n2.inputs["Scale"].default_value = 2.2; n2.feature = "DISTANCE_TO_EDGE"
nt.links.new(tc.outputs["Object"], n1.inputs["Vector"]); nt.links.new(tc.outputs["Object"], n2.inputs["Vector"])
rp = nt.nodes.new("ShaderNodeValToRGB")
rp.color_ramp.elements[0].color = lin("#2a2927"); rp.color_ramp.elements[1].color = lin("#86817a")
nt.links.new(n1.outputs["Fac"], rp.inputs["Fac"]); nt.links.new(rp.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = .85
bump = nt.nodes.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = .35
mx = nt.nodes.new("ShaderNodeMath"); mx.operation = "ADD"
nt.links.new(n1.outputs["Fac"], mx.inputs[0]); nt.links.new(n2.outputs["Distance"], mx.inputs[1])
nt.links.new(mx.outputs["Value"], bump.inputs["Height"]); nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])

# papel da planta
PAPEL = bpy.data.materials.new("planta")
PAPEL.use_nodes = True
nt = PAPEL.node_tree
b = nt.nodes["Principled BSDF"]
it = nt.nodes.new("ShaderNodeTexImage"); it.image = bpy.data.images.load(PLANTA)
nt.links.new(it.outputs["Color"], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = .75


def box(name, loc, dim, m):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    bev = o.modifiers.new("bv", "BEVEL"); bev.width = .02; bev.segments = 2
    o.data.materials.append(m)
    return o


# ── chão: a planta ──
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 4, 0))
bpy.context.active_object.data.materials.append(PAPEL)

# ── a rocha: icosfera deformada por ruído, topo aplainado onde a casa assenta ──
TOP = 3.4
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1)
rock = bpy.context.active_object
bm = bmesh.new(); bm.from_mesh(rock.data)
for v in bm.verts:
    p = v.co.copy()
    d = noise.fractal(p * 1.1 + Vector((3, 1, 7)), 0.55, 2.0, 5) * .28 + abs(noise.noise(p * 2.6)) * .1
    v.co = p * (1 + d)
    v.co.x *= 8.4; v.co.y *= 5.4; v.co.z *= 3.4
    v.co.z += 0.9
    if v.co.z > TOP:
        v.co.z = TOP - (v.co.z - TOP) * .02
    if v.co.z < 0:
        v.co.z *= .15
bm.to_mesh(rock.data); bm.free()
bpy.ops.object.shade_smooth()
rock.data.materials.append(PEDRA)

# ── a casa (maquete branca) ──
z = TOP
for i, (w_, d_) in enumerate(((13.6, 7.6), (13.0, 7.0), (12.4, 6.4))):
    box(f"degrau{i}", (0, 0, z + .18), (w_, d_, .36), BRANCO)
    z += .36
cel = box("cela", (0, .9, z + 3.0), (9.6, 3.6, 6.0), BRANCO)
cols = []
H_COL = 6.0
for k in range(4):
    x = -4.5 + k * 3.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.46, depth=H_COL - .5, location=(x, -2.2, z + .25 + (H_COL - .5) / 2))
    c = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    c.data.materials.append(BRANCO)
    box(f"base{k}", (x, -2.2, z + .12), (1.2, 1.2, .24), BRANCO)
    box(f"capitel{k}", (x, -2.2, z + H_COL - .12), (1.2, 1.2, .24), BRANCO)
    cols.append(Vector((x, -2.2 - .46, z + H_COL * .5)))
z += H_COL
box("arquitrave", (0, 0, z + .45), (12.4, 6.4, .9), BRANCO)
z += .9
box("cornija", (0, 0, z + .12), (13.2, 7.0, .24), BRANCO)
z += .24
# frontão (prisma triangular)
me = bpy.data.meshes.new("frontao")
W2, D2, HP = 6.5, 3.3, 2.3
vs = [(-W2, -D2, 0), (W2, -D2, 0), (0, -D2, HP), (-W2, D2, 0), (W2, D2, 0), (0, D2, HP)]
fs = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
me.from_pydata([(x, y, zz + z) for x, y, zz in vs], [], fs)
fr = bpy.data.objects.new("frontao", me)
bpy.context.collection.objects.link(fr)
fr.data.materials.append(BRANCO)
# o ano no frontão, dourado
cu = bpy.data.curves.new("ano", "FONT")
cu.body = "2027"; cu.font = bpy.data.fonts.load(ANTON); cu.size = 1.75; cu.extrude = .08; cu.align_x = "CENTER"
ano = bpy.data.objects.new("ano", cu)
bpy.context.collection.objects.link(ano)
ano.rotation_euler = (math.pi / 2, 0, 0)
ano.location = (0, -D2 - .09, z + .28)
ano.data.materials.append(OURO)
TOPO_CASA = z + HP

# ── luz: sol rasante de fim de tarde pela esquerda + céu azul-marinho + recorte frio atrás ──
sd = bpy.data.lights.new("sol", "SUN"); sd.energy = 6.0; sd.color = (1.0, .74, .5); sd.angle = math.radians(2.0)
sol = bpy.data.objects.new("sol", sd); sol.rotation_euler = (math.radians(74), 0, math.radians(-72))
bpy.context.collection.objects.link(sol)
ad = bpy.data.lights.new("recorte", "AREA"); ad.energy = 900; ad.size = 12; ad.color = (.55, .68, .9)
ar = bpy.data.objects.new("recorte", ad); ar.location = (6, 16, 14); ar.rotation_euler = (math.radians(-50), math.radians(20), 0)
bpy.context.collection.objects.link(ar)
w = bpy.data.worlds.new("w"); w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = lin("#1D2A38")
w.node_tree.nodes["Background"].inputs[1].default_value = .18
scn.world = w

# ── câmera: 3/4 de frente, um pouco de cima; a maquete na metade de baixo (o título vai em cima) ──
cd = bpy.data.cameras.new("cam"); cd.lens = 62; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("cam", cd); bpy.context.collection.objects.link(cam)
scn.camera = cam
cam.location = (-17, -52, 11.0)
alvo = Vector((0.6, 0, 10.2))
cam.rotation_euler = (alvo - cam.location).to_track_quat("-Z", "Y").to_euler()
cd.dof.focus_distance = (Vector((0, -2.2, 6)) - cam.location).length

os.makedirs(OUT, exist_ok=True)
scn.render.image_settings.file_format = "PNG"
scn.render.filepath = os.path.join(OUT, "maquete.png")
bpy.context.view_layer.update()
pts = {}
for nome, p in zip(("saude", "familia", "financas", "deus"), cols):
    v = world_to_camera_view(scn, cam, p)
    pts[nome] = [v.x, 1 - v.y]
for nome, p in (("topo", Vector((0, 0, TOPO_CASA))), ("rocha_base", Vector((0, -6.4, 0.2)))):
    v = world_to_camera_view(scn, cam, p)
    pts[nome] = [v.x, 1 - v.y]
json.dump(pts, open(os.path.join(OUT, "pilares.json"), "w"))
bpy.ops.render.render(write_still=True)
print("BLENDER_OK", pts)
