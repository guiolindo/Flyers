"""É HOJE — GANCHO: "É HOJE" em metal, fincado no gramado REAL do sítio (drone rastreado), que acende em brasa no drop.
A luz das letras cai na grama e faz sombra (shadow catcher). Composição feita aqui mesmo, no compositor do Blender:
  final = placa × passe_de_sombra + render (RGBA)
Câmera = poses do track_plane.py (KLT + homografia + PnP, erro ~0,2 px). Placa = faixa larga com upscale (x 560–1180).
Uso: blender -b -P blender_hoje_drone.py -- <anton.ttf> <serif_it.ttf> <out_dir>
Env: TRACK, PLATES (pasta de PNG já graduada, índice = quadro do track), U, V (ponto de apoio no quadro de referência),
     WPX (largura do texto em px), PLATE0, NF, IGN (quadro da ignição, relativo), SPP, RS, BX0, BX1, STILL
"""
import json
import math
import os
import random
import sys

import bpy
import mathutils

argv = sys.argv[sys.argv.index("--") + 1:]
ANTON, SERIF, OUT = argv[0], argv[1], argv[2]
E = os.environ.get
TRACK, PLATES = E("TRACK"), E("PLATES")
U, V, WPX = float(E("U", "760")), float(E("V", "655")), float(E("WPX", "360"))
PLATE0, NF, IGN = int(E("PLATE0", "0")), int(E("NF", "100")), int(E("IGN", "12"))
SPP, RS = int(E("SPP", "64")), int(E("RS", "4"))
BX0, BX1 = int(E("BX0", "560")), int(E("BX1", "1180"))
random.seed(41226)

bpy.ops.wm.read_factory_settings(use_empty=True)
scn = bpy.context.scene
scn.render.engine = "CYCLES"
prefs = bpy.context.preferences.addons["cycles"].preferences
for dev in ("OPTIX", "CUDA"):
    try:
        prefs.compute_device_type = dev
        prefs.get_devices()
        if any(d.type == dev for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == dev
            break
    except Exception:
        pass
scn.cycles.device = "GPU"
scn.cycles.samples = SPP
scn.cycles.use_denoising = E("DN", "1") == "1"
try:
    scn.cycles.denoiser = "OPTIX"            # o OIDN cai no processador (i7-2600) e leva ~70 s por quadro
except Exception:
    pass
scn.cycles.use_adaptive_sampling = E("AS", "1") == "1"
scn.cycles.use_light_tree = E("LT", "1") == "1"
scn.cycles.max_bounces = 6
scn.cycles.sample_clamp_indirect = 6
scn.render.film_transparent = True
scn.view_settings.view_transform = "Standard"     # a placa já vem graduada: nada de curva em cima dela
scn.render.fps = 30
scn.render.use_motion_blur = E("MB", "1") == "1"
scn.render.motion_blur_shutter = 0.5
vl = scn.view_layers[0]
vl.cycles.use_pass_shadow_catcher = E("SC", "1") == "1"


def lin(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (1,)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


def heat_at(f):
    f = f - IGN
    if f < 0:
        return 0.0
    return ease(f / 12.0) * (1.0 - 0.25 * ease((f - 12) / 40.0) if f > 12 else 1.0)


# ── metal em brasa (mesmo material do plano-herói, para o corte casar) ──
def hot_metal(name, heat_scale, front_keys):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"      # brilha, mas não é amostrada como luz (render muito mais rápido)
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin("#1a1b1f")
    b.inputs["Metallic"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 14; n1.inputs["Detail"].default_value = 8
    L(tc.outputs["Object"], n1.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = .28; rr.inputs["To Max"].default_value = .6
    L(n1.outputs["Fac"], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 2.5; n2.inputs["Detail"].default_value = 4
    L(tc.outputs["Object"], n2.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "VECTOR"; mix.inputs["Factor"].default_value = .18
    L(tc.outputs["Object"], mix.inputs[4]); L(n2.outputs["Color"], mix.inputs[5])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 4.0
    L(mix.outputs[1], vo.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Max"].default_value = .022
    cr.inputs["To Min"].default_value = 1.0; cr.inputs["To Max"].default_value = 0.0
    L(vo.outputs["Distance"], cr.inputs["Value"])
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    front = nt.nodes.new("ShaderNodeValue")
    for f, v in front_keys:
        front.outputs[0].default_value = v
        front.outputs[0].keyframe_insert("default_value", frame=f)
    d = nt.nodes.new("ShaderNodeMath"); d.operation = "SUBTRACT"
    L(front.outputs[0], d.inputs[0]); L(sep.outputs["Y"], d.inputs[1])
    mk = nt.nodes.new("ShaderNodeMapRange"); mk.inputs["From Min"].default_value = -0.05; mk.inputs["From Max"].default_value = 0.35
    L(d.outputs["Value"], mk.inputs["Value"])
    n3 = nt.nodes.new("ShaderNodeTexNoise"); n3.inputs["Scale"].default_value = 3.0; n3.inputs["Detail"].default_value = 6
    L(tc.outputs["Object"], n3.inputs["Vector"])
    var = nt.nodes.new("ShaderNodeMapRange"); var.inputs["From Min"].default_value = .35; var.inputs["From Max"].default_value = .65
    var.inputs["To Min"].default_value = .45; var.inputs["To Max"].default_value = .95
    L(n3.outputs["Fac"], var.inputs["Value"])
    ck = nt.nodes.new("ShaderNodeMath"); ck.operation = "MULTIPLY_ADD"
    L(cr.outputs["Result"], ck.inputs[0]); ck.inputs[1].default_value = .55; L(var.outputs["Result"], ck.inputs[2])
    a0 = nt.nodes.new("ShaderNodeMath"); a0.operation = "MULTIPLY"
    L(ck.outputs["Value"], a0.inputs[0]); L(mk.outputs["Result"], a0.inputs[1])
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sn = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sn.inputs[0])
    # face da frente = normal apontando para trás do eixo local -Y do texto → usa a normal em espaço do objeto via True Normal
    ff = nt.nodes.new("ShaderNodeVectorTransform"); ff.vector_type = "NORMAL"; ff.convert_from = "WORLD"; ff.convert_to = "OBJECT"
    L(geo.outputs["Normal"], ff.inputs[0])
    sz = nt.nodes.new("ShaderNodeSeparateXYZ"); L(ff.outputs[0], sz.inputs[0])
    fm = nt.nodes.new("ShaderNodeMapRange"); fm.inputs["From Min"].default_value = 0.75; fm.inputs["From Max"].default_value = 0.97
    L(sz.outputs["Z"], fm.inputs["Value"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY"
    L(a0.outputs["Value"], add.inputs[0]); L(fm.outputs["Result"], add.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin("#2a0500")
    els[1].position, els[1].color = 1.0, lin("#FF8A3A")
    e = els.new(0.35); e.color = lin("#A0300A")
    e = els.new(0.7); e.color = lin("#E2632A")
    L(add.outputs["Value"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], b.inputs["Emission Color"])
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"
    L(add.outputs["Value"], em.inputs[0])
    hv = nt.nodes.new("ShaderNodeValue")
    for f in sorted(set([0, IGN - 1, IGN, IGN + 3, IGN + 7, IGN + 12, IGN + 20, IGN + 30, IGN + 52, NF])):
        hv.outputs[0].default_value = heat_at(f) * heat_scale
        hv.outputs[0].keyframe_insert("default_value", frame=f)
    L(hv.outputs[0], em.inputs[1])
    L(em.outputs["Value"], b.inputs["Emission Strength"])
    return m


# ── câmera rastreada ──
trk = json.load(open(TRACK))
W, H, FX = trk["w"], trk["h"], trk["fx"]
poses = trk["poses"]
pr = poses[trk["ref"]]
cd = bpy.data.cameras.new("cam")
cd.sensor_fit = "HORIZONTAL"
cd.sensor_width = 36
cd.lens = FX * 36 / W
cd.clip_start, cd.clip_end = 0.1, 5000
cam = bpy.data.objects.new("cam", cd)
bpy.context.collection.objects.link(cam)
scn.camera = cam
for f in range(NF):
    p = poses[min(PLATE0 + f, len(poses) - 1)]
    cam.matrix_world = mathutils.Matrix.Translation(p["loc"]) @ mathutils.Matrix(p["rot"]).to_4x4()
    cam.keyframe_insert("location", frame=f)
    cam.keyframe_insert("rotation_euler", frame=f)

Kinv = mathutils.Matrix(((1 / FX, 0, -W / 2 / FX), (0, 1 / FX, -H / 2 / FX), (0, 0, 1)))
dc = Kinv @ mathutils.Vector((U, V, 1))
dc = mathutils.Vector((dc.x, -dc.y, -dc.z))
dw = mathutils.Matrix(pr["rot"]) @ dc
C = mathutils.Vector(pr["loc"])
anchor = C + (-C.z / dw.z) * dw
dist = (anchor - C).length
world_w = WPX * dist / FX

# ── letras: "É" serifado itálico sobre o "HOJE" (mesmo lettering do plano-herói) ──
root = bpy.data.objects.new("txt", None)
bpy.context.collection.objects.link(root)


def make_text(body, fp, size, extrude, bevel, mat):
    cu = bpy.data.curves.new(body, "FONT")
    cu.body, cu.font, cu.size = body, bpy.data.fonts.load(fp), size
    cu.extrude, cu.bevel_depth, cu.bevel_resolution = extrude, bevel, 4
    cu.align_x = "CENTER"
    cu.space_character = 1.04
    ob = bpy.data.objects.new(body, cu)
    ob.data.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    ob.parent = root
    bpy.context.view_layer.update()
    return ob


fk = [(0, -0.3), (IGN, -0.3), (IGN + 5, 0.35), (IGN + 12, 1.0), (IGN + 18, 1.6), (NF, 1.6)]
hoje = make_text("HOJE", ANTON, 1.55, 0.16, 0.012, hot_metal("hoje", float(E("HEAT", "4.0")), fk))
hw, hh = hoje.dimensions.x, hoje.dimensions.y
e = make_text("É", SERIF, 1.2, 0.07, 0.006, hot_metal("e", float(E("HEAT", "4.0")) * .85, fk))
e.location = (-hw / 2 + e.dimensions.x / 2 + 0.05, hh + 0.07, 0.02)
# texto em pé: sistema local (x = largura, y = altura, z = espessura) → gira para ficar de pé no chão
s = world_w / hw
root.scale = (s, s, s)
root.rotation_euler = (math.pi / 2, 0, 0)
look = C - anchor
root.rotation_euler.z = math.atan2(look.x, -look.y)
root.location = anchor

# ── chão (shadow catcher) + sol baixo como na filmagem + luz quente das letras (mais forte que só a emissão) ──
if E("SC", "1") == "1":
    bpy.ops.mesh.primitive_plane_add(size=world_w * 60, location=(anchor.x, anchor.y, 0))
    bpy.context.active_object.is_shadow_catcher = True
sd = bpy.data.lights.new("sun", "SUN")
sd.energy = float(E("SUN", "1.3"))
sd.color = (1.0, 0.82, 0.62)
sd.angle = math.radians(1.5)
sun = bpy.data.objects.new("sun", sd)
sun.rotation_euler = (math.radians(62), 0, math.radians(-115))
bpy.context.collection.objects.link(sun)
glow_lights = []
for i, fx_ in enumerate((-0.38, -0.12, 0.14, 0.4) if E("GLOWL", "1") == "1" else ()):
    ld = bpy.data.lights.new(f"glow{i}", "POINT")
    ld.color = lin("#FF7A2E")[:3]
    ld.shadow_soft_size = world_w * 0.12
    ob = bpy.data.objects.new(f"glow{i}", ld)
    ob.parent = root
    ob.location = (fx_ * hw, hh * 0.35, 0.55)       # à frente da face (+Z local), meia altura
    bpy.context.collection.objects.link(ob)
    k = float(E("GLOW", "2.5")) * (world_w ** 2) * 260
    for f in sorted(set([0, IGN - 1, IGN, IGN + 3, IGN + 7, IGN + 12, IGN + 20, IGN + 30, IGN + 52, NF])):
        ld.energy = heat_at(f) * k
        ld.keyframe_insert("energy", frame=f)
w = bpy.data.worlds.new("w")
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.45, 0.5, 0.62, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = float(E("SKY", "0.25"))
scn.world = w

# ── brasas: sobem das letras depois da ignição ──
emm = bpy.data.materials.new("ember")
emm.cycles.emission_sampling = "NONE"
emm.use_nodes = True
en = emm.node_tree
en.nodes.remove(en.nodes["Principled BSDF"])
emi = en.nodes.new("ShaderNodeEmission")
emi.inputs["Color"].default_value = lin("#FF8A3A")
emi.inputs["Strength"].default_value = 25
en.links.new(emi.outputs["Emission"], en.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=1.0)
proto = bpy.context.active_object
proto.data.materials.append(emm)
mesh = proto.data
bpy.data.objects.remove(proto)
N = int(E("EMBERS", "120"))
for i in range(N):
    ob = bpy.data.objects.new("em", mesh)
    ob.parent = root
    bpy.context.collection.objects.link(ob)
    x0 = random.uniform(-hw * .55, hw * .55)
    z0 = random.uniform(-0.15, 0.15)
    y0 = random.uniform(0, hh)
    vy = random.uniform(.8, 2.4)
    vx = random.uniform(-.4, .4)
    ph = random.uniform(0, 6.28)
    rad = random.uniform(.0025, .006)
    born = IGN + random.uniform(0, NF - IGN)
    burst = random.random() < .4
    if burst:
        born = IGN + random.uniform(0, 4)
    for f in range(0, NF + 1, 3):
        t = (f - born) / 30.0
        if t < 0:
            ob.scale = (0, 0, 0)
            ob.location = (x0, y0, z0)
        else:
            sp = 2.2 if burst else 1.0
            ob.scale = (rad, rad, rad) if t < 2.2 else (0, 0, 0)
            ob.location = (x0 + vx * t * sp + .1 * math.sin(ph + t * 3), y0 + vy * t * sp, z0 + .25 * t * sp)
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("scale", frame=f)

# ── render: só a faixa larga (onde está a placa com upscale) ──
scn.render.resolution_x, scn.render.resolution_y = W * RS, H * RS
scn.render.use_border = True
scn.render.use_crop_to_border = True
scn.render.border_min_x, scn.render.border_max_x = BX0 / W, BX1 / W
scn.render.border_min_y, scn.render.border_max_y = 0, 1
scn.frame_start, scn.frame_end = 0, NF - 1

# ── compositor: placa × sombra + render ──
scn.use_nodes = True
nt = scn.node_tree
for n in list(nt.nodes):
    nt.nodes.remove(n)
rl = nt.nodes.new("CompositorNodeRLayers")
img = bpy.data.images.load(os.path.join(PLATES, sorted(os.listdir(PLATES))[0]))
img.source = "SEQUENCE"
pl = nt.nodes.new("CompositorNodeImage")
pl.image = img
pl.frame_duration = NF
pl.frame_start = 0
pl.frame_offset = PLATE0 - 1     # arquivo NNNN = quadro do track
sc = nt.nodes.new("CompositorNodeScale"); sc.space = "RENDER_SIZE"; sc.frame_method = "STRETCH"
nt.links.new(pl.outputs["Image"], sc.inputs["Image"])
# fim de tarde ("day for dusk"): a placa desce de exposição, perde saturação e as sombras esfriam;
# assim a brasa e a luz dela na grama aparecem como apareceriam de verdade
ex = nt.nodes.new("CompositorNodeExposure"); ex.inputs["Exposure"].default_value = float(E("PLATE_EV", "-1.1"))
nt.links.new(sc.outputs["Image"], ex.inputs["Image"])
hs = nt.nodes.new("CompositorNodeHueSat"); hs.inputs["Saturation"].default_value = .78
nt.links.new(ex.outputs["Image"], hs.inputs["Image"])
cb = nt.nodes.new("CompositorNodeColorBalance"); cb.correction_method = "LIFT_GAMMA_GAIN"
cb.lift = (0.97, 1.0, 1.06); cb.gain = (1.04, 0.98, 0.92)
nt.links.new(hs.outputs["Image"], cb.inputs["Image"])
mul = nt.nodes.new("CompositorNodeMixRGB"); mul.blend_type = "MULTIPLY"
nt.links.new(cb.outputs["Image"], mul.inputs[1])
if E("SC", "1") == "1":
    nt.links.new(rl.outputs["Shadow Catcher"], mul.inputs[2])
else:
    mul.inputs[2].default_value = (1, 1, 1, 1)
ao = nt.nodes.new("CompositorNodeAlphaOver")
nt.links.new(mul.outputs["Image"], ao.inputs[1]); nt.links.new(rl.outputs["Image"], ao.inputs[2])
co = nt.nodes.new("CompositorNodeComposite")
nt.links.new(ao.outputs["Image"], co.inputs["Image"])
scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGB"
scn.render.film_transparent = True
os.makedirs(OUT, exist_ok=True)
if E("STILL"):
    for st in E("STILL").split(","):
        scn.frame_set(int(st))
        scn.render.filepath = os.path.join(OUT, f"still_{int(st):04d}")
        bpy.ops.render.render(write_still=True)
else:
    scn.render.filepath = os.path.join(OUT, "drone_")
    bpy.ops.render.render(animation=True)
print("BLENDER_OK", round(world_w, 2), [round(x, 2) for x in anchor])
