"""Projeto de Vida 2027 — PAISAGEM: estrada saindo de quem olha até o alto de um morro, onde está a casa sobre a rocha;
 o sol de 2027 nasce atrás dela. (Mesma casa/rocha da maquete, agora como destino da caminhada.)
Env/args iguais ao blender_maquete.py.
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



# ── terreno: colinas + morro da casa + vale da estrada (malha em grade, deslocada por ruído) ──
HX, HY = 6.0, 135.0         # onde fica a casa (destino no fim da estrada)
def caminho(t):
    """estrada: de perto da câmera (t=0) até o pé do morro (t=1), em curva suave."""
    y = -6 + t * (HY - 16 + 6)
    x = HX * t + 16 * math.sin(t * 5.2 + .3) * (1 - t) ** .9
    return x, y
PTS = [caminho(i / 200) for i in range(201)]
def dist_caminho(x, y):
    return min(math.hypot(x - px, y - py) for px, py in PTS[::2])
def altura(x, y, d=None):
    base = noise.fractal(Vector((x * .010, y * .010, 0)), .5, 2.0, 4) * 3.2
    det = noise.noise(Vector((x * .05, y * .05, 3))) * .45
    if d is None:
        d = dist_caminho(x, y) if -20 < y < HY else 99
    k = min(1.0, max(0.0, (d - 3) / 14))               # perto da estrada o chão fica liso e baixo (o vale)
    h = base * (.25 + .75 * k) + det * k + (k * 2.2 if y < HY - 25 else 0)
    h += 18 * math.exp(-(((x - HX) / 34) ** 2 + ((y - HY) / 24) ** 2))       # o morro
    h += 70 * max(0, noise.fractal(Vector((x * .006, 9, 0)), .5, 2, 4) * .5 + .55) * min(1, max(0, (y - 300) / 120))   # serras ao fundo
    return h
N = 520
bpy.ops.mesh.primitive_grid_add(x_subdivisions=N, y_subdivisions=N, size=1)
ter = bpy.context.active_object
bm = bmesh.new(); bm.from_mesh(ter.data)
col = bm.verts.layers.float.new("estrada")
SX, SY, OY = 700, 760, 330
for v in bm.verts:
    x, y = v.co.x * SX, v.co.y * SY + OY
    d = dist_caminho(x, y) if -20 < y < HY + 2 else 99
    h = altura(x, y, d)
    road = max(0.0, 1 - max(d - 1.6, 0) / 1.2)
    if d < 5:                                                    # a estrada acompanha o chão, um pouco rebaixada
        h -= .25 * max(0, 1 - d / 5)
    v.co = Vector((x, y, h))
    v[col] = road
bm.to_mesh(ter.data); bm.free()
bpy.ops.object.shade_smooth()
ter.data.update()
# material do chão: capim dourado/verde + terra na estrada
CH = bpy.data.materials.new("chao"); CH.use_nodes = True
nt = CH.node_tree; b = nt.nodes["Principled BSDF"]
at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "estrada"; at.attribute_type = "GEOMETRY"
tcg = nt.nodes.new("ShaderNodeTexCoord")
nz = nt.nodes.new("ShaderNodeTexNoise"); nz.inputs["Scale"].default_value = .025; nz.inputs["Detail"].default_value = 12; nz.inputs["Roughness"].default_value = .65
nt.links.new(tcg.outputs["Object"], nz.inputs["Vector"])
rg = nt.nodes.new("ShaderNodeValToRGB")
rg.color_ramp.elements[0].color = lin("#2f4a1e"); rg.color_ramp.elements[1].color = lin("#b39552")
e_ = rg.color_ramp.elements.new(.45); e_.color = lin("#5a6e2a")
e_ = rg.color_ramp.elements.new(.7); e_.color = lin("#8e8a3e")
nt.links.new(nz.outputs["Fac"], rg.inputs["Fac"])
mixc = nt.nodes.new("ShaderNodeMix"); mixc.data_type = "RGBA"
mixc.inputs[7].default_value = lin("#b59a74")
nt.links.new(at.outputs["Fac"], mixc.inputs[0]); nt.links.new(rg.outputs["Color"], mixc.inputs[6])
nt.links.new(mixc.outputs[2], b.inputs["Base Color"])
b.inputs["Roughness"].default_value = .92
nb = nt.nodes.new("ShaderNodeTexNoise"); nb.inputs["Scale"].default_value = 3.0; nb.inputs["Detail"].default_value = 10
nt.links.new(tcg.outputs["Object"], nb.inputs["Vector"])
bp = nt.nodes.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = .35
nt.links.new(nb.outputs["Fac"], bp.inputs["Height"]); nt.links.new(bp.outputs["Normal"], b.inputs["Normal"])
ter.data.materials.append(CH)

# capim de verdade só perto da câmera (fios com partículas; o resto é textura)
vg = ter.vertex_groups.new(name="perto")
for v in ter.data.vertices:
    dd = (v.co - Vector((0, -10, v.co.z))).length
    w_ = math.exp(-dd / 45) * (1 - v.groups[0].weight if v.groups else 1)
    if w_ > .02:
        vg.add([v.index], w_, "REPLACE")
ps = ter.modifiers.new("capim", "PARTICLE_SYSTEM").particle_system
pst = ps.settings
pst.type = "HAIR"; pst.count = int(os.environ.get("CAPIM", "260000")); pst.hair_length = .55
pst.use_advanced_hair = True; pst.child_type = "INTERPOLATED"; pst.rendered_child_count = 4
pst.root_radius = .5; pst.tip_radius = 0; pst.radius_scale = .012
pst.brownian_factor = .08; pst.factor_random = .6; pst.length_random = .6
ps.vertex_group_density = "perto"
CAP = bpy.data.materials.new("capim"); CAP.use_nodes = True
cb_ = CAP.node_tree.nodes["Principled BSDF"]; cb_.inputs["Base Color"].default_value = lin("#8f8240"); cb_.inputs["Roughness"].default_value = .7
ter.data.materials.append(CAP); pst.material_slot = "capim"
# estrada sem capim
for v in ter.data.vertices:
    pass

# árvores: copas baixas (icosferas deformadas) espalhadas pelo campo, fora da estrada
ARV = bpy.data.materials.new("arvore"); ARV.use_nodes = True
ab = ARV.node_tree.nodes["Principled BSDF"]; ab.inputs["Base Color"].default_value = lin("#2d3f1c"); ab.inputs["Roughness"].default_value = .9
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1)
copa = bpy.context.active_object
bm = bmesh.new(); bm.from_mesh(copa.data)
for v in bm.verts:
    v.co *= 1 + noise.noise(v.co * 2.2) * .35
bm.to_mesh(copa.data); bm.free(); copa.data.materials.append(ARV)
copa.location = (0, 0, -500)
random.seed(7)
n_ = 0
while n_ < 90:
    x, y = random.uniform(-160, 170), random.uniform(20, 300)
    if dist_caminho(x, y) < 12 or math.hypot(x - HX, y - HY) < 40:
        continue
    o = bpy.data.objects.new("arv", copa.data); bpy.context.collection.objects.link(o)
    sc = random.uniform(2.5, 5.5)
    o.scale = (sc, sc, sc * random.uniform(.8, 1.2))
    o.location = (x, y, altura(x, y) + sc * .7)
    n_ += 1

# ── a rocha no topo do morro e a casa em cima ──
BASEZ = altura(HX, HY)
TOP = BASEZ + 3.4
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=6, radius=1)
rock = bpy.context.active_object
bm = bmesh.new(); bm.from_mesh(rock.data)
for v in bm.verts:
    p = v.co.copy()
    d = noise.fractal(p * 1.1 + Vector((3, 1, 7)), 0.55, 2.0, 5) * .28 + abs(noise.noise(p * 2.6)) * .1
    v.co = p * (1 + d)
    v.co.x *= 9.4; v.co.y *= 6.4; v.co.z *= 5.0
    v.co.z += BASEZ - 1.2
    if v.co.z > TOP:
        v.co.z = TOP - (v.co.z - TOP) * .02
    v.co.x += HX; v.co.y += HY
bm.to_mesh(rock.data); bm.free()
bpy.ops.object.shade_smooth()
rock.data.materials.append(PEDRA)
# ── a casa (maquete branca) ──
z = TOP
OFF = Vector((HX, HY, 0))
for i, (w_, d_) in enumerate(((13.6, 7.6), (13.0, 7.0), (12.4, 6.4))):
    box(f"degrau{i}", (HX, HY, z + .18), (w_, d_, .36), BRANCO)
    z += .36
cel = box("cela", (HX, HY + .9, z + 3.0), (9.6, 3.6, 6.0), BRANCO)
cols = []
H_COL = 6.0
for k in range(4):
    x = -4.5 + k * 3.0
    bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=.46, depth=H_COL - .5, location=(HX + x, HY - 2.2, z + .25 + (H_COL - .5) / 2))
    c = bpy.context.active_object
    bpy.ops.object.shade_smooth()
    c.data.materials.append(BRANCO)
    box(f"base{k}", (HX + x, HY - 2.2, z + .12), (1.2, 1.2, .24), BRANCO)
    box(f"capitel{k}", (HX + x, HY - 2.2, z + H_COL - .12), (1.2, 1.2, .24), BRANCO)
    cols.append(Vector((HX + x, HY - 2.2 - .46, z + H_COL * .5)))
z += H_COL
box("arquitrave", (HX, HY, z + .45), (12.4, 6.4, .9), BRANCO)
z += .9
box("cornija", (HX, HY, z + .12), (13.2, 7.0, .24), BRANCO)
z += .24
# frontão (prisma triangular)
me = bpy.data.meshes.new("frontao")
W2, D2, HP = 6.5, 3.3, 2.3
vs = [(-W2, -D2, 0), (W2, -D2, 0), (0, -D2, HP), (-W2, D2, 0), (W2, D2, 0), (0, D2, HP)]
fs = [(0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
me.from_pydata([(x + HX, y + HY, zz + z) for x, y, zz in vs], [], fs)
fr = bpy.data.objects.new("frontao", me)
bpy.context.collection.objects.link(fr)
fr.data.materials.append(BRANCO)
# o ano no frontão, dourado
cu = bpy.data.curves.new("ano", "FONT")
cu.body = "2027"; cu.font = bpy.data.fonts.load(ANTON); cu.size = 1.75; cu.extrude = .08; cu.align_x = "CENTER"
ano = bpy.data.objects.new("ano", cu)
bpy.context.collection.objects.link(ano)
ano.rotation_euler = (math.pi / 2, 0, 0)
ano.location = (HX, HY - D2 - .09, z + .28)
ano.data.materials.append(OURO)
TOPO_CASA = z + HP


# ── céu do nascer do sol (Nishita), sol atrás da casa; névoa leve ──
w = bpy.data.worlds.new("w"); w.use_nodes = True
wn = w.node_tree
sky = wn.nodes.new("ShaderNodeTexSky"); sky.sky_type = "NISHITA"
sky.sun_elevation = math.radians(float(os.environ.get("SOL_EL", "4.5")))
sky.sun_rotation = math.radians(float(os.environ.get("SOL_ROT", "0")))
sky.altitude = 400; sky.air_density = 1.2; sky.dust_density = 2.5; sky.sun_intensity = .8; sky.sun_size = math.radians(2.2)
wn.links.new(sky.outputs["Color"], wn.nodes["Background"].inputs["Color"])
wn.nodes["Background"].inputs["Strength"].default_value = float(os.environ.get("SKY", ".35"))
scn.world = w
# névoa só num volume limitado (névoa no mundo apagaria o céu)
bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 330, 60))
nv = bpy.context.active_object; nv.scale = (1200, 760, 140)
NV = bpy.data.materials.new("nevoa"); NV.use_nodes = True
NV.node_tree.nodes.remove(NV.node_tree.nodes["Principled BSDF"])
vs_ = NV.node_tree.nodes.new("ShaderNodeVolumeScatter"); vs_.inputs["Density"].default_value = float(os.environ.get("NEVOA", ".0035")); vs_.inputs["Anisotropy"].default_value = .75
NV.node_tree.links.new(vs_.outputs["Volume"], NV.node_tree.nodes["Material Output"].inputs["Volume"])
nv.data.materials.append(NV)
scn.cycles.volume_step_rate = 4
# sol direcional casando com o céu (mais controle das sombras)
sd = bpy.data.lights.new("sol", "SUN"); sd.energy = float(os.environ.get("SUN", "3.0")); sd.color = (1.0, .66, .38); sd.angle = math.radians(1.5)
sol = bpy.data.objects.new("sol", sd)
sol.rotation_euler = (math.radians(90 - float(os.environ.get("SOL_EL", "4.5"))), 0, math.radians(180 + float(os.environ.get("SOL_ROT", "0"))))
bpy.context.collection.objects.link(sol)
# preenchimento suave na fachada (a casa fica em contraluz; um pouco de luz para ler os pilares)
fd = bpy.data.lights.new("fill", "AREA"); fd.energy = float(os.environ.get("FILL", "9000")); fd.size = 30; fd.color = (1, .85, .7)
fl = bpy.data.objects.new("fill", fd); fl.location = (HX - 30, HY - 70, TOP + 30)
fl.rotation_euler = (Vector((HX, HY, TOP + 4)) - fl.location).to_track_quat("-Z", "Y").to_euler()
bpy.context.collection.objects.link(fl)

# ── câmera: na estrada, olhos de gente, olhando para a casa no morro ──
cd = bpy.data.cameras.new("cam"); cd.lens = float(os.environ.get("LENS", "42")); cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36
cam = bpy.data.objects.new("cam", cd); bpy.context.collection.objects.link(cam)
scn.camera = cam
cx0, cy0 = caminho(0.0)
cam.location = (cx0 - 2, cy0 - 8, altura(cx0, cy0 - 8) + float(os.environ.get("CAM_H", "6.5")))
alvo = Vector((HX, HY, TOP + float(os.environ.get("ALVO_Z", "14"))))
cam.rotation_euler = (alvo - cam.location).to_track_quat("-Z", "Y").to_euler()
os.makedirs(OUT, exist_ok=True)
scn.render.image_settings.file_format = "PNG"
scn.render.filepath = os.path.join(OUT, "maquete.png")
bpy.context.view_layer.update()
pts = {}
for nome, p in zip(("saude", "familia", "financas", "deus"), cols):
    v = world_to_camera_view(scn, cam, p)
    pts[nome] = [v.x, 1 - v.y]
for nome, p in (("topo", Vector((HX, HY, TOPO_CASA))), ("sol", Vector((HX, HY + 300, TOP + 30)))):
    v = world_to_camera_view(scn, cam, p)
    pts[nome] = [v.x, 1 - v.y]
json.dump(pts, open(os.path.join(OUT, "pilares.json"), "w"))
bpy.ops.render.render(write_still=True)
print("BLENDER_OK", pts)
