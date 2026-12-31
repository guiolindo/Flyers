"""Contagem 2027 em 3D (Blender/Cycles): numero de ouro macico em pe sobre pedra molhada, relogio de bronze atras e o sol nascendo por tras.
uso: python cena3d.py <tela> <progresso 0..1> <png> [amostras] [escala%]      telas: d:<texto>[:<giro graus>:<proximo>]   ex.: d:7   d:7:60:6   d:2026"""
import sys, math, bpy, os
AQ = os.path.dirname(os.path.abspath(__file__)); R = math.radians
SEG = None; EXTRA = None
def limpa():
    global NUMC; bpy.ops.wm.read_factory_settings(use_empty=True); _dim.clear(); NUMC = bpy.data.collections.new('NUM')
def mat(nome, cor, metal=0., rug=.4, emi=None, forca=0., bump=0., escala=40., verniz=0.):
    m = bpy.data.materials.new(nome); m.use_nodes = True; n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']; b.inputs['Base Color'].default_value = (*cor, 1); b.inputs['Metallic'].default_value = metal; b.inputs['Roughness'].default_value = rug
    if verniz: b.inputs['Coat Weight'].default_value = verniz; b.inputs['Coat Roughness'].default_value = .06
    if emi: b.inputs['Emission Color'].default_value = (*emi, 1); b.inputs['Emission Strength'].default_value = forca
    if bump:
        tc = n.new('ShaderNodeTexCoord'); z = n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value = escala; z.inputs['Detail'].default_value = 8; bp = n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .02
        l.new(tc.outputs['Object'], z.inputs['Vector']); l.new(z.outputs['Fac'], bp.inputs['Height']); l.new(bp.outputs['Normal'], b.inputs['Normal']); mr = n.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = max(rug - .10, .03); mr.inputs['To Max'].default_value = rug + .14; l.new(z.outputs['Fac'], mr.inputs['Value']); l.new(mr.outputs['Result'], b.inputs['Roughness'])
    return m
_dim = {}
def texto(ch, alt, prof, m_face):
    """um algarismo macico, altura real alt, base em z = 0, centrado em x"""
    c = bpy.data.curves.new('t', 'FONT'); c.body = ch; c.font = bpy.data.fonts.load(AQ + '/Anton-Regular.ttf', check_existing=True); c.align_x = 'CENTER'; c.resolution_u = 32; o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o)
    if ch not in _dim: c.body = '0' if ch in ':' else ch; bpy.context.view_layer.update(); _dim[ch] = (o.dimensions.y, min(v[1] for v in o.bound_box), (min(v[0] for v in o.bound_box) + max(v[0] for v in o.bound_box)) / 2, o.dimensions.x); c.body = ch
    h, y0, cx, w = _dim[ch]; k = alt / h; c.size = k; c.extrude = prof / 2 - .05; c.bevel_depth = .05; c.bevel_resolution = 5; c.offset = -.03; c.materials.append(m_face); o['w'] = w * k; o['y0'] = y0 * k; o['cx'] = cx * k; NUMC.objects.link(o); return o
def bloco(a, b, giro, alt, prof, m, x=0.):
    """bloco giratorio: mostra a ate ficar de lado (90 graus) e b dali em diante, para nunca aparecer um atras do outro"""
    if b and giro >= 90: a, giro = b, giro - 180
    b = ''
    e = bpy.data.objects.new('eixo', None); bpy.context.collection.objects.link(e); e.location = (x, 0, 0); w = 0
    for k, tx in enumerate((a, b)):
        if not tx: continue
        n = len(tx); os_ = [texto(q, alt, prof if not b else prof * .5, m) for q in tx]; tot = sum(o['w'] for o in os_) + .16 * (n - 1); xx = -tot / 2
        for o in os_: px = xx + o['w'] / 2; xx += o['w'] + .16; s = -1 if k else 1; o.rotation_euler = (R(90), 0, R(180) if k else 0); dy = (prof * .25 * (1 if k else -1)) if b else 0; o.location = (s * (px - o['cx']), dy, .03 - o['y0']); o.parent = e
        w = max(w, tot)
    e.rotation_euler = (0, 0, R(giro)); return w
def area(loc, alvo, tx, ty, cor, w):
    d = bpy.data.lights.new('a', 'AREA'); d.shape = 'RECTANGLE'; d.size, d.size_y = tx, ty; d.color = cor; d.energy = w; o = bpy.data.objects.new('a', d); o.location = loc; bpy.context.collection.objects.link(o)
    from mathutils import Vector; o.rotation_euler = (Vector(alvo) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def ceu(p):
    """fundo: gradiente do amanhecer (emissao), sol atras do horizonte; p = 0 noite, 1 sol nascendo"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 60, 16)); o = bpy.context.object; o.scale = (190, 90, 1); o.rotation_euler = (R(90), 0, 0); m = bpy.data.materials.new('ceu'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); out = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission'); l.new(em.outputs[0], out.inputs[0]); ge = n.new('ShaderNodeNewGeometry'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(ge.outputs['Position'], sp.inputs[0])
    def mth(op, a, b=None): q = n.new('ShaderNodeMath'); q.operation = op; [l.new(v, q.inputs[i]) if hasattr(v, 'node') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((a, b)) if v is not None]; return q.outputs[0]
    zs = -2.6 + 4.3 * p; dx = mth('MULTIPLY', sp.outputs['X'], .42); dz = mth('SUBTRACT', sp.outputs['Z'], zs); r2 = mth('SQRT', mth('ADD', mth('MULTIPLY', dx, dx), mth('MULTIPLY', dz, dz))); rp = n.new('ShaderNodeValToRGB'); l.new(mth('DIVIDE', r2, 34.), rp.inputs[0]); e = rp.color_ramp.elements; pal = [(0, (1.5, 1.28, .82)), (.035, (1.25, .80, .32)), (.075, (1., .46, .12)), (.17, (.62, .17, .045)), (.36, (.16, .055, .075)), (.62, (.022, .026, .075)), (1, (.004, .007, .022))]
    e[0].position, e[1].position = 0, 1; e[0].color = (*pal[0][1], 1); e[1].color = (*pal[-1][1], 1)
    for pos, c in pal[1:-1]: x = e.new(pos); x.color = (*c, 1)
    nz = n.new('ShaderNodeTexNoise'); mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.035, 1, .24); l.new(ge.outputs['Position'], mp.inputs[0]); l.new(mp.outputs[0], nz.inputs['Vector']); nz.inputs['Detail'].default_value = 7; nz.inputs['Scale'].default_value = 1.; mr = n.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .36; mr.inputs['From Max'].default_value = .68; mr.inputs['To Min'].default_value = .35; mr.inputs['To Max'].default_value = 1.35; l.new(nz.outputs[0], mr.inputs[0])
    l.new(rp.outputs[0], em.inputs['Color']); l.new(mth('MULTIPLY', mr.outputs[0], .30 + 1.9 * p), em.inputs['Strength']); o.data.materials.append(m)
def relogio(p, seg):
    """aro de bronze com 60 marcas; as marcas ja passadas pegam luz; o ponteiro e uma haste fina"""
    br = mat('bronze', (.62, .34, .12), 1, .22, bump=.03, escala=30); ac = mat('aceso', (1, .72, .34), 1, .22, emi=(1, .55, .16), forca=1.7); apg = mat('apagado', (.20, .12, .06), 1, .42); RR, z0, y = 3.42, 2.62, 1.3
    bpy.ops.mesh.primitive_torus_add(major_radius=RR, minor_radius=.045, major_segments=256, minor_segments=20, location=(0, y, z0), rotation=(R(90), 0, 0)); bpy.context.object.data.materials.append(br); bpy.ops.object.shade_smooth(); NUMC.objects.link(bpy.context.object)
    for k in range(60):
        if 23 < k < 37: continue
        big = k % 5 == 0; a = R(k * 6); L = .34 if big else .17; r = RR - .13 - L / 2; bpy.ops.mesh.primitive_cube_add(size=1, location=(r * math.sin(a), y, z0 + r * math.cos(a)), rotation=(0, a, 0)); o = bpy.context.object; o.scale = (.075 if big else .032, .09, L); o.data.materials.append(ac if (0 < k <= seg) else apg); bv = o.modifiers.new('b', 'BEVEL'); bv.width = .012; bv.segments = 2
    a = R(seg * 6); L = .95; r = RR + .12 - L / 2; bpy.ops.mesh.primitive_cube_add(size=1, location=(r * math.sin(a), y - .16, z0 + r * math.cos(a)), rotation=(0, a, 0)); o = bpy.context.object; o.scale = (.05, .05, L); o.data.materials.append(mat('pont', (1, .9, .75), 1, .15, emi=(1, .82, .55), forca=5))
def monta(tela, p):
    limpa(); sc = bpy.context.scene; ouro = mat('ouro', (1., .60, .17), 1, .17, bump=.030, escala=2.6, verniz=.0); pd = tela.split(':'); t = pd[1]; giro = float(pd[2]) if len(pd) > 2 and pd[2] != 'FELIZ' else 0.
    if pd[0] == '@': EXTRA(ouro, p)
    elif len(t) <= 2: bloco(t, pd[3] if len(pd) > 3 else '', giro, 4.45, 1.0, ouro); relogio(p, SEG if SEG is not None else 50 + 10 * p)
    elif pd[0] == 't':                                                # t:MMSS:  relogio digital
        alt = 3.05; W_ = 1.72; xs = [-2.78, -1.06, 1.06, 2.78]; [bloco(q, '', 0, alt, .9, ouro, x) for q, x in zip(t, xs)]
        for z in (.92, 2.02): bpy.ops.mesh.primitive_uv_sphere_add(radius=.17, segments=48, ring_count=24, location=(0, 0, z)); o = bpy.context.object; bpy.ops.object.shade_smooth(); o.data.materials.append(ouro); NUMC.objects.link(o)
    else:                                                                                  # a:2026[:giro:7]  ano; so o ultimo bloco gira
        alt = 3.45; xs = [-3.06, -1.02, 1.02, 3.06]
        if 'FELIZ' in tela:                                                               # palavras em 3D, flutuando acima
            cr = ouro; c = bpy.data.curves.new('f', 'FONT'); c.body = 'FELIZ ANO NOVO'; c.font = bpy.data.fonts.load(AQ + '/Anton-Regular.ttf', check_existing=True); c.align_x = 'CENTER'; c.size = 1.36; c.extrude = .07; c.bevel_depth = .016; c.offset = .010; c.bevel_resolution = 4; c.resolution_u = 24; c.space_character = 1.16; c.materials.append(cr); o = bpy.data.objects.new('f', c); bpy.context.collection.objects.link(o); NUMC.objects.link(o); o.rotation_euler = (R(90), 0, 0); o.location = (0, -.1, 4.16)
        for k, (q, x) in enumerate(zip(t, xs)): bloco(q, pd[3] if k == 3 and len(pd) > 3 else '', giro if k == 3 else 0, alt, 1.0, ouro, x)
    bpy.ops.mesh.primitive_plane_add(size=130, location=(0, 25, 0)); g = bpy.context.object; g.data.materials.append(mat('pedra', (.012, .011, .013), 0, .17, bump=.55, escala=.9))
    ceu(p); contra = area((0, 7, 3.4 + 1.2 * p), (0, 0, 2.6), 11, 5, (1, .50, .18), 500 + 2600 * p)          # contraluz do sol: so no numero e no relogio
    contra.light_linking.receiver_collection = NUMC
    for loc, tx, ty, cor, w in (((-6.5, -11, 6.8), 5, 7, (1, .74, .46), 330 + 420 * p), ((7.5, -9, 5.2), 2.2, 7, (.42, .58, 1.), 260 + 60 * p)): l_ = area(loc, (0, 0, 2.2), tx, ty, cor, w); l_.light_linking.receiver_collection = NUMC
    # rebatedor atras da camera: e ele que aparece "dentro" do ouro
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, -24, 9), rotation=(R(90), 0, 0)); rb = bpy.context.object; rb.scale = (60, 22, 1); m = bpy.data.materials.new('reb'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); ou = n.new('ShaderNodeOutputMaterial'); em = n.new('ShaderNodeEmission'); l.new(em.outputs[0], ou.inputs[0]); tc = n.new('ShaderNodeTexCoord'); sp = n.new('ShaderNodeSeparateXYZ'); l.new(tc.outputs['UV'], sp.inputs[0]); rp = n.new('ShaderNodeValToRGB'); l.new(sp.outputs['Y'], rp.inputs[0]); e = rp.color_ramp.elements; e[0].position, e[1].position = .05, .56; e[0].color = (.10, .045, .015, 1); e[1].color = (1.35, 1.12, .78, 1)
    for ps, co in ((.15, (.62, .36, .14)), (.245, (.95, .62, .28)), (.275, (.26, .13, .045)), (.35, (.55, .30, .11)), (.45, (1.05, .74, .38))): q = e.new(ps); q.color = (*co, 1)
    l.new(rp.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.15 + .75 * p; rb.data.materials.append(m); rb.visible_camera = False; rb.visible_diffuse = False
    cd = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', cd); bpy.context.collection.objects.link(cam); cam.location = (0, -15.5, 1.15); cam.rotation_euler = (R(90 + 3.55), 0, 0); cd.lens = 42; cd.dof.use_dof = True; cd.dof.focus_distance = 15.1; cd.dof.aperture_fstop = .9; sc.camera = cam
    w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.004, .006, .014, 1); sc.world = w; return sc
def render(sc, png, amostras=64, esc=50):
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = amostras; c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 6; c.diffuse_bounces = 2; c.glossy_bounces = 5; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 6
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, esc; sc.view_settings.view_transform = 'Khronos PBR Neutral'; sc.view_settings.exposure = 0.; sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = png; bpy.ops.render.render(write_still=True)
if __name__ == '__main__':
    a = sys.argv[1:]; import time; t0 = time.time(); render(monta(a[0], float(a[1])), os.path.abspath(a[2]), int(a[3]) if len(a) > 3 else 48, int(a[4]) if len(a) > 4 else 50); print('tempo', round(time.time() - t0, 1))
