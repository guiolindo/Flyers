"""Cenário 3D (Blender 4.2, Cycles/OptiX) para as fotos de airsoft: galpão tático escuro com sol entrando por janelas
altas à direita, névoa volumétrica, contêineres, barris amarelo/preto (cores da Hard Point), barreiras de concreto e
luminárias industriais ao fundo. Câmera de celular (26 mm equiv.), vertical 9:16, na altura do peito e inclinada para
baixo, como nas fotos — o chão casa com o chão da foto. Fundo desfocado (f/2.2, foco a 2,6 m onde a pessoa fica).
Roda no PC (tarefa `script`, linguagem blender): blender -b -P cenario_galpao.py -- <largura> <altura> <pitch_graus> <amostras>
Grava em $PONTE_SAIDA: galpao_<pitch>.png
"""
import math
import os
import sys
import bpy

args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
LARG = int(args[0]) if len(args) > 0 else 1080
ALT = int(args[1]) if len(args) > 1 else 1920
PITCH = float(args[2]) if len(args) > 2 else 16.0
AMOSTRAS = int(args[3]) if len(args) > 3 else 160
FOCO = float(args[4]) if len(args) > 4 else 2.8                         # distância da pessoa (m), medida na foto
CAM_Z = float(args[5]) if len(args) > 5 else 1.55                       # altura da câmera (m)
NOME = args[6] if len(args) > 6 else f'galpao_{int(PITCH)}'
SAIDA = os.environ.get('PONTE_SAIDA', '.')
ENTRADA = os.environ.get('PONTE_ENTRADA', '.')

bpy.ops.wm.read_factory_settings(use_empty=True)
cena = bpy.context.scene
cena.render.engine = 'CYCLES'
prefs = bpy.context.preferences.addons['cycles'].preferences
for tipo in ('OPTIX', 'CUDA'):
    try:
        prefs.compute_device_type = tipo
        prefs.get_devices()
        for d in prefs.devices:
            d.use = True
        break
    except Exception:
        continue
cena.cycles.device = 'GPU'
cena.cycles.samples = AMOSTRAS
cena.cycles.use_denoising = True
cena.cycles.volume_bounces = 1
cena.cycles.max_bounces = 6
cena.render.resolution_x, cena.render.resolution_y = LARG, ALT
cena.render.film_transparent = False
cena.view_settings.view_transform = 'AgX'
cena.view_settings.look = 'AgX - Medium High Contrast'


def mat(nome, cor, rug=.8, metal=0.0, ruido=None, bump=0.0, escala=3.0, emissao=None, forca=0.0):
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*cor, 1)
    bsdf.inputs['Roughness'].default_value = rug
    bsdf.inputs['Metallic'].default_value = metal
    if ruido:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = escala
        nz.inputs['Detail'].default_value = 12
        nz.inputs['Roughness'].default_value = .62
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        rampa = nt.nodes.new('ShaderNodeValToRGB')
        rampa.color_ramp.elements[0].color = (*[c * ruido for c in cor], 1)
        rampa.color_ramp.elements[1].color = (*cor, 1)
        nt.links.new(nz.outputs['Fac'], rampa.inputs['Fac'])
        nt.links.new(rampa.outputs['Color'], bsdf.inputs['Base Color'])
        r2 = nt.nodes.new('ShaderNodeMapRange')
        r2.inputs['To Min'].default_value = rug - .25
        r2.inputs['To Max'].default_value = min(1, rug + .15)
        nt.links.new(nz.outputs['Fac'], r2.inputs['Value'])
        nt.links.new(r2.outputs['Result'], bsdf.inputs['Roughness'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = bump
            nt.links.new(nz.outputs['Fac'], bp.inputs['Height'])
            nt.links.new(bp.outputs['Normal'], bsdf.inputs['Normal'])
    if emissao:
        bsdf.inputs['Emission Color'].default_value = (*emissao, 1)
        bsdf.inputs['Emission Strength'].default_value = forca
    return m


def pbr(nome, prefixo, escala=1.0, tinta=(1, 1, 1), metal=0.0, relevo=1.0):
    """material com textura de FOTO real (Poly Haven, CC0): cor + rugosidade + normal, projeção em caixa."""
    caminho = os.path.join(ENTRADA, prefixo + '_diff.jpg')
    if not os.path.exists(caminho):
        return None
    m = bpy.data.materials.new(nome)
    m.use_nodes = True
    nt = m.node_tree
    bsdf = nt.nodes['Principled BSDF']
    bsdf.inputs['Metallic'].default_value = metal
    tc = nt.nodes.new('ShaderNodeTexCoord')
    mp = nt.nodes.new('ShaderNodeMapping')
    mp.inputs['Scale'].default_value = (escala, escala, escala)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])

    def img(suf, cor):
        n = nt.nodes.new('ShaderNodeTexImage')
        n.image = bpy.data.images.load(os.path.join(ENTRADA, f'{prefixo}_{suf}.jpg'))
        n.image.colorspace_settings.name = 'sRGB' if cor else 'Non-Color'
        n.projection = 'BOX'
        n.projection_blend = .25
        nt.links.new(mp.outputs['Vector'], n.inputs['Vector'])
        return n
    d = img('diff', True)
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.blend_type = 'MULTIPLY'
    mix.inputs['Factor'].default_value = 1.0
    nt.links.new(d.outputs['Color'], mix.inputs['A'])
    mix.inputs['B'].default_value = (*tinta, 1)
    nt.links.new(mix.outputs['Result'], bsdf.inputs['Base Color'])
    if os.path.exists(os.path.join(ENTRADA, prefixo + '_rough.jpg')):
        nt.links.new(img('rough', False).outputs['Color'], bsdf.inputs['Roughness'])
    if os.path.exists(os.path.join(ENTRADA, prefixo + '_nor.jpg')):
        nm = nt.nodes.new('ShaderNodeNormalMap')
        nm.inputs['Strength'].default_value = relevo
        nt.links.new(img('nor', False).outputs['Color'], nm.inputs['Color'])
        nt.links.new(nm.outputs['Normal'], bsdf.inputs['Normal'])
    return m


def caixa(nome, loc, dim, material, rot=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o = bpy.context.object
    o.name = nome
    o.scale = (dim[0] / 2, dim[1] / 2, dim[2] / 2)
    o.rotation_euler[2] = math.radians(rot)
    o.data.materials.append(material)
    return o


def cilindro(nome, loc, r, h, material):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, location=loc, vertices=48)
    o = bpy.context.object
    o.name = nome
    o.data.materials.append(material)
    bpy.ops.object.shade_smooth()
    return o


# ---------------- materiais
concreto_chao = mat('chao', (.30, .29, .27), rug=.30, ruido=.40, bump=.20, escala=2.2)   # acetinado/úmido: reflete as luzes
concreto_parede = mat('parede', (.28, .28, .27), rug=.9, ruido=.5, bump=.4, escala=1.4)
aco = mat('aco', (.18, .18, .19), rug=.45, metal=1.0, ruido=.6, escala=6)
conteiner_a = mat('conteiner_a', (.10, .16, .20), rug=.6, metal=.4, ruido=.55, bump=.2, escala=4)    # azul-petróleo
conteiner_b = mat('conteiner_b', (.30, .10, .07), rug=.6, metal=.4, ruido=.55, bump=.2, escala=4)    # ferrugem
amarelo = mat('barril_am', (.78, .62, .05), rug=.4, metal=.2, ruido=.5, escala=8)
preto = mat('barril_pr', (.03, .03, .03), rug=.35, metal=.3, ruido=.5, escala=8)
madeira = mat('caixote', (.35, .24, .14), rug=.8, ruido=.5, bump=.3, escala=10)
# texturas reais quando foram enviadas junto (senão fica o procedural)
concreto_chao = pbr('chao_pbr', 'concrete_floor_worn_001', .35, (.85, .85, .85)) or concreto_chao
concreto_parede = pbr('parede_pbr', 'concrete_wall_008', .25, (.75, .75, .78)) or concreto_parede
conteiner_a = pbr('cont_a_pbr', 'container_side', .30, (.55, .75, .85), .3) or conteiner_a
conteiner_b = pbr('cont_b_pbr', 'rusty_corrugated_iron', .30, (1, 1, 1), .3) or conteiner_b
aco = pbr('aco_pbr', 'rusty_metal_02', .6, (.6, .6, .6), .8) or aco
madeira = pbr('madeira_pbr', 'plywood', .8, (.9, .8, .7)) or madeira
lampada = mat('lampada', (1, 1, 1), emissao=(1.0, .78, .5), forca=60)
vidro_janela = mat('janela', (.6, .7, .8), emissao=(.85, .9, 1.0), forca=6)

# ---------------- galpão (a câmera olha para +Y; a pessoa fica em y≈2,6)
caixa('chao', (0, 14, -.05), (40, 40, .1), concreto_chao)
caixa('parede_fundo', (0, 26, 5), (40, .4, 10), concreto_parede)
caixa('parede_esq', (-9, 14, 5), (.4, 40, 10), concreto_parede)
# parede da direita COM ABERTURAS (o sol entra por elas e desenha fachos na névoa); grades projetam listras
caixa('parede_dir_baixo', (9, 14, 2.75), (.4, 40, 5.5), concreto_parede)
caixa('parede_dir_alto', (9, 14, 8.85), (.4, 40, 2.3), concreto_parede)
JAN = [10 + i * 3.4 for i in range(5)]                                # atrás das pessoas (elas ficam em y≈2,6)
bordas = [-6] + [y + 1.2 for y in JAN]
fins = [y - 1.2 for y in JAN] + [34]
for k, (y0, y1) in enumerate(zip(bordas, fins)):
    if y1 > y0:
        caixa(f'parede_dir_entre{k}', (9, (y0 + y1) / 2, 6.6), (.4, y1 - y0, 2.2), concreto_parede)
for i, y in enumerate(JAN):
    for k in (-.8, 0, .8):
        caixa(f'grade_v{i}{k}', (8.85, y + k, 6.6), (.08, .07, 2.2), aco)
    caixa(f'grade_h{i}', (8.85, y, 6.6), (.08, 2.4, .07), aco)
    caixa(f'pilar_d{i}', (8.4, y + 1.7, 4.8), (.4, .4, 9.6), aco)
    caixa(f'pilar_e{i}', (-8.4, y + 1.7, 4.8), (.4, .4, 9.6), aco)
for i in range(7):
    caixa(f'viga{i}', (0, 5 + i * 3.4, 8.9), (18, .25, .5), aco)
for j in range(4):
    caixa(f'tercas{j}', (-6 + j * 4, 14, 8.55), (.18, 40, .2), aco)
# contêineres empilhados nas laterais, barris, caixotes e barreiras (cobertura de CQB)
caixa('cont1', (-5.0, 8.5, 1.3), (2.45, 6.1, 2.6), conteiner_a, 3)
caixa('cont2', (-5.0, 8.8, 3.9), (2.45, 6.1, 2.6), conteiner_b, -2)
caixa('cont3', (5.2, 11, 1.3), (2.45, 6.1, 2.6), conteiner_b, -4)
caixa('cont4', (-1.0, 17, 1.3), (6.1, 2.45, 2.6), conteiner_a, 0)
for n, (x, y) in enumerate([(3.2, 9.5), (3.8, 10.1), (3.4, 10.7), (-3.6, 15.5), (-4.1, 16.1)]):
    cilindro(f'barril{n}', (x, y, .45), .3, .9, amarelo if n % 2 == 0 else preto)
caixa('caixote1', (-2.6, 8.2, .5), (1.0, 1.0, 1.0), madeira, 12)
caixa('caixote2', (-2.6, 8.2, 1.4), (.8, .8, .8), madeira, 30)
caixa('caixote3', (2.4, 13.5, .45), (1.2, .9, .9), madeira, -8)
for n, x in enumerate((-1.2, 1.4)):
    caixa(f'barreira{n}', (x, 11.5, .5), (1.8, .5, 1.0), concreto_parede, 6 * (1 if n else -1))
# luminárias industriais penduradas ao fundo (bokeh quente)
for n, (x, y) in enumerate([(-3, 14), (3, 14), (-3, 20), (3, 20), (0, 24)]):
    caixa(f'fio{n}', (x, y, 8.2), (.02, .02, 1.4), aco)
    cilindro(f'cupula{n}', (x, y, 7.45), .35, .15, aco)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.12, location=(x, y, 7.32))
    bpy.context.object.data.materials.append(lampada)
    bpy.ops.object.light_add(type='SPOT', location=(x, y, 7.3))
    s = bpy.context.object
    s.data.energy = 600
    s.data.color = (1.0, .78, .5)
    s.data.spot_size = math.radians(75)
    s.data.shadow_soft_size = .2

# ---------------- luz: sol pelas janelas da direita (fachos na névoa) + céu fraco
bpy.ops.object.light_add(type='SUN', location=(20, 10, 15))
sol = bpy.context.object
sol.data.energy = 22.0
sol.data.color = (.86, .92, 1.0)
sol.data.angle = math.radians(.8)
from mathutils import Vector  # noqa: E402
sol.rotation_euler = Vector((-1.0, -.55, -.62)).to_track_quat('-Z', 'Y').to_euler()   # da direita/fundo para a câmera: contraluz e fachos visíveis
mundo = bpy.data.worlds.new('mundo')
cena.world = mundo
mundo.use_nodes = True
mundo.node_tree.nodes['Background'].inputs['Color'].default_value = (.02, .025, .03, 1)
mundo.node_tree.nodes['Background'].inputs['Strength'].default_value = .08
# névoa volumétrica no galpão inteiro (mais densa perto do chão)
bpy.ops.mesh.primitive_cube_add(location=(0, 11, 4.6))
nevoa = bpy.context.object
nevoa.scale = (8.9, 15, 4.9)                                       # passa 30 cm abaixo do piso: sem conflito no plano do chão                                       # começa atrás da câmera (sem linha no chão)
mv = bpy.data.materials.new('nevoa')
mv.use_nodes = True
nt = mv.node_tree
nt.nodes.remove(nt.nodes['Principled BSDF'])
vol = nt.nodes.new('ShaderNodeVolumePrincipled')
vol.inputs['Color'].default_value = (.85, .88, .92, 1)
vol.inputs['Anisotropy'].default_value = .45
tc = nt.nodes.new('ShaderNodeTexCoord')
sep = nt.nodes.new('ShaderNodeSeparateXYZ')
nt.links.new(tc.outputs['Generated'], sep.inputs['Vector'])
mr = nt.nodes.new('ShaderNodeMapRange')
mr.inputs['To Min'].default_value = .020                              # embaixo: mais densa
mr.inputs['To Max'].default_value = .007                              # em cima: rala
nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
nz = nt.nodes.new('ShaderNodeTexNoise')
nz.inputs['Scale'].default_value = 1.6
nz.inputs['Detail'].default_value = 4
nt.links.new(tc.outputs['Generated'], nz.inputs['Vector'])
mult = nt.nodes.new('ShaderNodeMath')
mult.operation = 'MULTIPLY'
nt.links.new(mr.outputs['Result'], mult.inputs[0])
mr2 = nt.nodes.new('ShaderNodeMapRange')
mr2.inputs['To Min'].default_value = .4
mr2.inputs['To Max'].default_value = 1.6
nt.links.new(nz.outputs['Fac'], mr2.inputs['Value'])
nt.links.new(mr2.outputs['Result'], mult.inputs[1])
nt.links.new(mult.outputs['Value'], vol.inputs['Density'])
nt.links.new(vol.outputs['Volume'], nt.nodes['Material Output'].inputs['Volume'])
nevoa.data.materials.append(mv)

# ---------------- câmera de celular, vertical, inclinada para baixo
bpy.ops.object.camera_add(location=(0, 2.6 - FOCO, CAM_Z))          # a pessoa fica em y≈2,6
cam = bpy.context.object
cena.camera = cam
cam.rotation_euler = (math.radians(90 - PITCH), 0, 0)
cam.data.sensor_fit = 'VERTICAL'
cam.data.sensor_height = 36
cam.data.lens = 26 * 1.0                                               # 26 mm equivalente (celular)
cam.data.dof.use_dof = True
cam.data.dof.focus_distance = FOCO
cam.data.dof.aperture_fstop = 8.0                                   # equivalente de celular: fundo quase nítido

# quinas chanfradas em tudo (caixa perfeita denuncia 3D)
for ob in list(cena.objects):
    if ob.type == 'MESH' and ob.name.startswith(('cont', 'caixote', 'barreira', 'parede', 'pilar', 'viga')):
        bv = ob.modifiers.new('chanfro', 'BEVEL')
        bv.width = .03 if not ob.name.startswith('parede') else .06
        bv.segments = 3
cena.render.filepath = os.path.join(SAIDA, NOME + '.png')
bpy.ops.render.render(write_still=True)
print('ok', cena.render.filepath)
