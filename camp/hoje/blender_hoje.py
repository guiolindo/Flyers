"""É HOJE — plano-herói em CG (Blender/Cycles), roda no PC (RTX 2060) via ponte.
Conceito: "1000 Graus". As letras são metal escuro que, no drop, esquenta até a incandescência
(laranja do Camp); contraluz quente atravessa a névoa (raios volumétricos) e faíscas sobem.
Uso: blender -b -P blender_hoje.py -- <anton.ttf> <instrument_serif_italic.ttf> <out_dir>
Env: STILL=<quadro> (só um quadro) · SPP (amostras, padrão 64) · RES (escala %, padrão 100) · NF (quadros, padrão 100)
"""
import math
import os
import random
import sys

import bpy
import mathutils

argv = sys.argv[sys.argv.index("--") + 1:]
ANTON, SERIF, OUT = argv[0], argv[1], argv[2]
SPP = int(os.environ.get("SPP", "64"))
RES = int(os.environ.get("RES", "100"))
NF = int(os.environ.get("NF", "100"))
random.seed(4122026)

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
scn.cycles.use_denoising = True
try:
    scn.cycles.denoiser = "OPTIX"
except Exception:
    pass
scn.cycles.max_bounces = 6
scn.cycles.diffuse_bounces = 2
scn.cycles.glossy_bounces = 3
scn.cycles.transmission_bounces = 2
scn.cycles.volume_bounces = 0
scn.cycles.volume_step_rate = 2.0
scn.cycles.sample_clamp_indirect = 8
scn.view_settings.view_transform = "AgX"
scn.view_settings.look = "AgX - High Contrast"
scn.view_settings.exposure = -0.4
scn.render.fps = 30
scn.render.resolution_x, scn.render.resolution_y = 1080, 1920
scn.render.resolution_percentage = RES
scn.render.use_motion_blur = True
scn.render.motion_blur_shutter = 0.5
scn.frame_start, scn.frame_end = 0, NF - 1


def lin(h, a=1.0):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)


def ease(t):
    t = min(max(t, 0.0), 1.0)
    return 1 - (1 - t) ** 3


# ── tempo: quadro 0 = drop (impacto); o calor sobe em ~0,5 s e assenta ──
def heat_at(f):
    if f < 0:
        return 0.0
    rise = ease(f / 14.0)
    settle = 1.0 - 0.3 * ease((f - 14) / 40.0) if f > 14 else 1.0
    return rise * settle


# ── materiais ──
def hot_metal(name, base_hex, heat_scale):
    """metal escuro com crosta; no calor, as fissuras (voronoi) e o fundo delas brilham em brasa."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    m.cycles.emission_sampling = "NONE"      # brilha, mas não é amostrada como luz (render muito mais rápido)
    nt = m.node_tree
    L = nt.links.new
    b = nt.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = lin(base_hex)
    b.inputs["Metallic"].default_value = 0.9
    tc = nt.nodes.new("ShaderNodeTexCoord")
    # crosta: rugosidade variando
    n1 = nt.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 14; n1.inputs["Detail"].default_value = 8
    L(tc.outputs["Object"], n1.inputs["Vector"])
    rr = nt.nodes.new("ShaderNodeMapRange"); rr.inputs["To Min"].default_value = .28; rr.inputs["To Max"].default_value = .6
    L(n1.outputs["Fac"], rr.inputs["Value"]); L(rr.outputs["Result"], b.inputs["Roughness"])
    # fissuras: voronoi distância à borda, deformada por ruído
    n2 = nt.nodes.new("ShaderNodeTexNoise"); n2.inputs["Scale"].default_value = 2.5; n2.inputs["Detail"].default_value = 4
    L(tc.outputs["Object"], n2.inputs["Vector"])
    mix = nt.nodes.new("ShaderNodeMix"); mix.data_type = "VECTOR"; mix.inputs["Factor"].default_value = .18
    L(tc.outputs["Object"], mix.inputs[4]); L(n2.outputs["Color"], mix.inputs[5])
    vo = nt.nodes.new("ShaderNodeTexVoronoi"); vo.feature = "DISTANCE_TO_EDGE"; vo.inputs["Scale"].default_value = 4.0
    L(mix.outputs[1], vo.inputs["Vector"])
    cr = nt.nodes.new("ShaderNodeMapRange"); cr.inputs["From Min"].default_value = 0.0; cr.inputs["From Max"].default_value = .022
    cr.inputs["To Min"].default_value = 1.0; cr.inputs["To Max"].default_value = 0.0
    L(vo.outputs["Distance"], cr.inputs["Value"])
    # frente de calor subindo pela letra (Y local = altura) + variação larga + fissura fina
    sep = nt.nodes.new("ShaderNodeSeparateXYZ"); L(tc.outputs["Object"], sep.inputs[0])
    front = nt.nodes.new("ShaderNodeValue")
    for f, v in [(-1, -0.3), (0, -0.3), (5, 0.35), (12, 1.0), (18, 1.6), (NF, 1.6)]:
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
    add0 = nt.nodes.new("ShaderNodeMath"); add0.operation = "MULTIPLY"
    L(ck.outputs["Value"], add0.inputs[0]); L(mk.outputs["Result"], add0.inputs[1])
    # só a face da frente acende; laterais e chanfro ficam metal escuro (desenham a letra)
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sn = nt.nodes.new("ShaderNodeSeparateXYZ"); L(geo.outputs["Normal"], sn.inputs[0])
    ff = nt.nodes.new("ShaderNodeMapRange"); ff.inputs["From Min"].default_value = -0.75; ff.inputs["From Max"].default_value = -0.97
    L(sn.outputs["Y"], ff.inputs["Value"])
    add = nt.nodes.new("ShaderNodeMath"); add.operation = "MULTIPLY"
    L(add0.outputs["Value"], add.inputs[0]); L(ff.outputs["Result"], add.inputs[1])
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    els = ramp.color_ramp.elements
    els[0].position, els[0].color = 0.0, lin("#3a0800")
    els[1].position, els[1].color = 1.0, lin("#FFC070")
    e = els.new(0.35); e.color = lin("#C8501E")
    e = els.new(0.7); e.color = lin("#F07A2E")
    L(add.outputs["Value"], ramp.inputs["Fac"])
    L(ramp.outputs["Color"], b.inputs["Emission Color"])
    em = nt.nodes.new("ShaderNodeMath"); em.operation = "MULTIPLY"
    L(add.outputs["Value"], em.inputs[0])
    hv = nt.nodes.new("ShaderNodeValue")
    for f in [-1, 0, 3, 7, 10, 14, 20, 30, 40, 54, 70, NF]:
        hv.outputs[0].default_value = heat_at(f) * heat_scale
        hv.outputs[0].keyframe_insert("default_value", frame=f)
    L(hv.outputs[0], em.inputs[1])
    L(em.outputs["Value"], b.inputs["Emission Strength"])
    return m


M_HOJE = hot_metal("hoje", "#1a1b1f", 4.2)
M_E = hot_metal("e", "#1a1b1f", 3.6)

floor_m = bpy.data.materials.new("floor")
floor_m.use_nodes = True
fb = floor_m.node_tree.nodes["Principled BSDF"]
fb.inputs["Base Color"].default_value = lin("#0B0D10")
fb.inputs["Roughness"].default_value = 0.18
fb.inputs["Specular IOR Level"].default_value = 0.6
# poças/umidade: rugosidade variando
fnt = floor_m.node_tree
fn = fnt.nodes.new("ShaderNodeTexNoise")
fn.inputs["Scale"].default_value = 1.6
fr = fnt.nodes.new("ShaderNodeMapRange")
fr.inputs["To Min"].default_value = 0.08
fr.inputs["To Max"].default_value = 0.55
fnt.links.new(fn.outputs["Fac"], fr.inputs["Value"])
fnt.links.new(fr.outputs["Result"], fb.inputs["Roughness"])


# ── letras ──
def make_text(body, font_path, size, extrude, bevel, mat):
    cu = bpy.data.curves.new(body, "FONT")
    cu.body = body
    cu.font = bpy.data.fonts.load(font_path)
    cu.size = size
    cu.extrude = extrude
    cu.bevel_depth = bevel
    cu.bevel_resolution = 4
    cu.align_x = "CENTER"
    cu.space_character = 1.04
    ob = bpy.data.objects.new(body, cu)
    ob.data.materials.append(mat)
    bpy.context.collection.objects.link(ob)
    ob.rotation_euler = (math.pi / 2, 0, 0)
    bpy.context.view_layer.update()
    return ob


hoje = make_text("HOJE", ANTON, 1.55, 0.16, 0.012, M_HOJE)
bpy.context.view_layer.update()
hw, hh = hoje.dimensions.x, hoje.dimensions.y
hoje.location = (0, 0, 0)  # base da fonte no chão
e = make_text("É", SERIF, 1.2, 0.07, 0.006, M_E)
bpy.context.view_layer.update()
# "É" em itálico serifado encaixado sobre o H, levemente à frente (lettering, não linha digitada)
ew = e.dimensions.x
e.location = (-hw / 2 + ew / 2 + 0.05, 0.02, hh + 0.07)
e.rotation_euler = (math.pi / 2, 0, 0)
TOP = hh * 0.8 + 1.0

# ── chão ──
bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 8, 0))
bpy.context.active_object.data.materials.append(floor_m)

# ── luz ──
def add_light(kind, name, loc, rot, energy, color, **kw):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy
    ld.color = color[:3]
    for k, v in kw.items():
        setattr(ld, k, v)
    ob = bpy.data.objects.new(name, ld)
    ob.location = loc
    ob.rotation_euler = rot
    bpy.context.collection.objects.link(ob)
    return ob, ld


# contraluz quente atrás das letras, apontando para a câmera → raios na névoa
back, back_d = add_light("SPOT", "back", (0.3, 5.0, 1.1), (math.radians(92), 0, math.radians(180)), 9000,
                         lin("#FF8A3D"), spot_size=math.radians(42), spot_blend=0.5, shadow_soft_size=0.15)
for f, v in [(-1, 500), (0, 500), (2, 8000), (10, 4500), (40, 2800), (NF, 2500)]:
    back_d.energy = v
    back_d.keyframe_insert("energy", frame=f)
# recorte frio de cima (azul-marinho do Camp) para desenhar as faces
key, key_d = add_light("AREA", "key", (0, -3.5, 5.5), (math.radians(35), 0, 0), 260, lin("#8FA7C9"), size=3.0)
# bordas laranja laterais
add_light("AREA", "rimL", (-4.5, 1.5, 1.5), (math.radians(90), 0, math.radians(-110)), 380, lin("#E2632A"), size=1.5)
add_light("AREA", "rimR", (4.5, 1.5, 1.5), (math.radians(90), 0, math.radians(110)), 380, lin("#E2632A"), size=1.5)

# mundo: quase preto + névoa volumétrica
w = bpy.data.worlds.new("w")
w.use_nodes = True
wn = w.node_tree
wn.nodes["Background"].inputs[0].default_value = lin("#06070a")
wn.nodes["Background"].inputs[1].default_value = 0.4
vs = wn.nodes.new("ShaderNodeVolumeScatter")
vs.inputs["Density"].default_value = 0.022
vs.inputs["Anisotropy"].default_value = 0.55
wn.links.new(vs.outputs["Volume"], wn.nodes["World Output"].inputs["Volume"])
scn.world = w

# ── faíscas (brasas) subindo ──
em = bpy.data.materials.new("ember")
em.cycles.emission_sampling = "NONE"
em.use_nodes = True
en = em.node_tree
en.nodes.remove(en.nodes["Principled BSDF"])
emi = en.nodes.new("ShaderNodeEmission")
emi.inputs["Color"].default_value = lin("#FFB060")
emi.inputs["Strength"].default_value = 30
en.links.new(emi.outputs["Emission"], en.nodes["Material Output"].inputs["Surface"])
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.006)
proto = bpy.context.active_object
proto.data.materials.append(em)
mesh = proto.data
bpy.data.objects.remove(proto)
N = int(os.environ.get("EMBERS", "150"))
for i in range(N):
    ob = bpy.data.objects.new("em", mesh)
    bpy.context.collection.objects.link(ob)
    x0 = random.uniform(-hw * 0.9, hw * 0.9)
    y0 = random.uniform(-1.8, 2.5)
    z0 = random.uniform(-1.5, 2.6)
    vz = random.uniform(0.6, 1.8)
    vx = random.uniform(-0.25, 0.25)
    ph = random.uniform(0, 6.28)
    s = random.uniform(0.5, 1.6)
    burst = random.random() < 0.45   # parte nasce no impacto, empurrada para fora
    for f in range(-2, NF + 1, 3):
        t = f / 30.0
        if burst:
            if f < 0:
                ob.scale = (0, 0, 0)
                ob.location = (x0 * 0.4, 0.1, 0.3)
            else:
                k = 1 - math.exp(-t * 3.2)
                ob.scale = (s, s, s)
                ob.location = (x0 * 0.4 + vx * 6 * k + x0 * 0.9 * k, 0.1 - 1.6 * k * random.uniform(.3, 1),
                               0.3 + 2.6 * k * vz + 0.35 * math.sin(ph + t * 3))
        else:
            ob.scale = (s, s, s)
            ob.location = (x0 + vx * t + 0.12 * math.sin(ph + t * 2.3), y0 + 0.08 * math.cos(ph + t * 1.7),
                           z0 + vz * t * 0.45)
        ob.keyframe_insert("location", frame=f)
        ob.keyframe_insert("scale", frame=f)

# ── câmera: começa baixa e perto, recua e sobe; tremor no impacto ──
cd = bpy.data.cameras.new("cam")
cd.lens = 32
cd.dof.use_dof = True
cd.dof.aperture_fstop = 2.2
cam = bpy.data.objects.new("cam", cd)
bpy.context.collection.objects.link(cam)
scn.camera = cam
tgt = bpy.data.objects.new("tgt", None)
bpy.context.collection.objects.link(tgt)
cd.dof.focus_object = tgt
tr = cam.constraints.new("TRACK_TO")
tr.target = tgt
tr.track_axis = "TRACK_NEGATIVE_Z"
tr.up_axis = "UP_Y"
for f in range(-2, NF + 1, 2):
    k = ease(f / NF) if f > 0 else 0
    shake = math.exp(-max(f, 0) / 7.0) * (0.05 if f >= 0 else 0)
    cam.location = (0.12 - 0.12 * k + shake * random.uniform(-1, 1),
                    -2.5 - 1.25 * k,
                    0.25 + 0.5 * k + shake * random.uniform(-1, 1))
    cam.keyframe_insert("location", frame=f)
    tgt.location = (0, 0, 0.78 + 0.1 * k)
    tgt.keyframe_insert("location", frame=f)

scn.render.image_settings.file_format = "PNG"
scn.render.image_settings.color_mode = "RGB"
scn.render.image_settings.color_depth = "8"
os.makedirs(OUT, exist_ok=True)
if os.environ.get("STILL"):
    for st in os.environ["STILL"].split(","):
        scn.frame_set(int(st))
        scn.render.filepath = os.path.join(OUT, f"still_{int(st):04d}")
        bpy.ops.render.render(write_still=True)
else:
    scn.render.filepath = os.path.join(OUT, "hoje_")
    scn.render.use_overwrite = False        # retomável: pula quadros já renderizados
    bpy.ops.render.render(animation=True)
print("BLENDER_OK", round(hw, 2), round(hh, 2))
