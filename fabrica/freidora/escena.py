"""Freidora de aire inventada, sin marca, modelada por piezas. 1 unidad = 1 dm."""
import bpy, bmesh, math, os, random
from mathutils import Vector, Matrix
W = os.path.abspath(os.environ.get("FREI_W", "w/")) + "/"
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
R = random.Random(7)
PI = math.pi

# ---------- materiales ----------
def mat(n, col, rough=.4, metal=0., emis=None, fuerza=0., coat=0., bump=None, trans=0., alpha=1., sss=0., aniso=0.):
    m = bpy.data.materials.new(n); m.use_nodes = True
    t = m.node_tree; b = t.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal; b.inputs["Coat Weight"].default_value = coat
    b.inputs["Coat Roughness"].default_value = .08; b.inputs["Transmission Weight"].default_value = trans
    b.inputs["Anisotropic"].default_value = aniso
    if sss:
        b.inputs["Subsurface Weight"].default_value = sss; b.inputs["Subsurface Radius"].default_value = (.08, .04, .015)
    if emis:
        b.inputs["Emission Color"].default_value = (*emis, 1); b.inputs["Emission Strength"].default_value = fuerza
    if bump:
        esc, f = bump
        c = t.nodes.new("ShaderNodeTexCoord"); z = t.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = esc
        z.inputs["Detail"].default_value = 6
        u = t.nodes.new("ShaderNodeBump"); u.inputs["Strength"].default_value = f; u.inputs["Distance"].default_value = .03
        t.links.new(c.outputs["Object"], z.inputs["Vector"]); t.links.new(z.outputs["Fac"], u.inputs["Height"]); t.links.new(u.outputs["Normal"], b.inputs["Normal"])
    return m
ROJO = mat("rojo", (.20, .012, .008), .32, .35, coat=.6)
NEGRO = mat("negro", (.012, .012, .013), .38, 0, coat=.15)
NEGROM = mat("negromate", (.02, .02, .021), .6, 0, bump=(60, .12))
ORO = mat("oro", (.83, .52, .18), .22, 1)
ACERO = mat("acero", (.62, .62, .63), .24, 1, aniso=.6)
ACEROB = mat("acerobrillo", (.75, .75, .76), .12, 1)
ALU = mat("aluminio", (.55, .56, .58), .38, 1, bump=(40, .05))
COBRE = mat("cobre", (.80, .30, .11), .25, 1)
ANTI = mat("antiadherente", (.018, .018, .02), .3, .2, coat=.3, bump=(90, .08))
PCB = mat("pcb", (.006, .09, .035), .35, 0, coat=.5)
CHIP = mat("chip", (.015, .015, .016), .45)
BLANCO = mat("blanco", (.8, .78, .74), .45)
AZUL = mat("azul", (.01, .05, .25), .35)
AMAR = mat("amarillo", (.75, .42, .02), .4)
RES = mat("resistencia", (.10, .07, .06), .45, .6, emis=(1, .045, .002), fuerza=0)
LUZP = mat("pantalla", (0, 0, 0), .4, emis=(1, .50, .12), fuerza=5)
VID = mat("vidrio", (.9, .95, 1), .02, trans=1)
GOMA = mat("goma", (.015, .015, .015), .8)

def patata():
    m = mat("patata", (.80, .42, .08), .42, sss=.25, coat=.25, bump=(14, .5))
    t = m.node_tree; b = t.nodes["Principled BSDF"]
    c = t.nodes.new("ShaderNodeTexCoord"); z = t.nodes.new("ShaderNodeTexNoise"); z.inputs["Scale"].default_value = 3.5; z.inputs["Detail"].default_value = 5
    r = t.nodes.new("ShaderNodeValToRGB"); e = r.color_ramp.elements
    e[0].position = .35; e[0].color = (.42, .13, .015, 1); e[1].position = .62; e[1].color = (.86, .50, .11, 1)
    t.links.new(c.outputs["Object"], z.inputs["Vector"]); t.links.new(z.outputs["Fac"], r.inputs["Fac"]); t.links.new(r.outputs["Color"], b.inputs["Base Color"])
    return m
PAT = patata()

# ---------- geometría ----------
def obj(n, me, m, padre, loc=(0, 0, 0), rot=(0, 0, 0), liso=35):
    o = bpy.data.objects.new(n, me); S.collection.objects.link(o)
    if m: me.materials.append(m)
    o.parent = padre; o.location = loc; o.rotation_euler = rot
    if liso:
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(liso))
    return o
def contorno(w, d, r, n=14):
    """Rectángulo redondeado, centrado, en sentido antihorario."""
    p = []
    for k, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for i in range(n + 1):
            a = PI / 2 * (k + i / n)
            p.append((sx * (w / 2 - r) + r * math.cos(a), sy * (d / 2 - r) + r * math.sin(a)))
    return p
def lofta(filas, cierra=True, tapa=(True, True)):
    """filas = [(puntos2d, z)]; une contornos del mismo número de puntos."""
    bm = bmesh.new(); vs = [[bm.verts.new((x, y, z)) for x, y in p] for p, z in filas]
    n = len(vs[0]); m = len(vs)
    for j in range(m if cierra else m - 1):
        a, b = vs[j], vs[(j + 1) % m]
        for i in range(n):
            bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    if not cierra:
        if tapa[0]: bm.faces.new(vs[0][::-1])
        if tapa[1]: bm.faces.new(vs[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("m"); bm.to_mesh(me); bm.free(); return me
def caja(w, d, h, r=.1, b=.04, z=0):
    """Bloque macizo de esquinas redondeadas y cantos suaves."""
    f = []
    for a in (0, 30, 60, 90):
        k = b * (1 - math.sin(math.radians(a))); f.append((contorno(w - 2 * k, d - 2 * k, max(r - k, .005)), z + b * (1 - math.cos(math.radians(a)))))
    for a in (90, 60, 30, 0):
        k = b * (1 - math.sin(math.radians(a))); f.append((contorno(w - 2 * k, d - 2 * k, max(r - k, .005)), z + h - b * (1 - math.cos(math.radians(a)))))
    return lofta(f, False)
def funda(w, d, r, z0, z1, e, b=.03, fondo=False):
    """Pared hueca de grosor e; con fondo queda como una olla."""
    c = lambda k: contorno(w - 2 * k, d - 2 * k, max(r - k, .01))
    if fondo:
        return lofta([(c(b + .12), z0), (c(.03), z0 + .06), (c(0), z0 + .18), (c(0), z1 - b), (c(b), z1), (c(e - b), z1), (c(e), z1 - b), (c(e), z0 + .2), (c(e + .1), z0 + e)], False)
    return lofta([(c(b), z0), (c(0), z0 + b), (c(0), z1 - b), (c(b), z1), (c(e - b), z1), (c(e), z1 - b), (c(e), z0 + b), (c(e - b), z0)], True)
def cil(r, h, n=64, b=.02, z=0, hueco=0):
    c = lambda q: [(q * math.cos(2 * PI * i / n), q * math.sin(2 * PI * i / n)) for i in range(n)]
    if hueco:
        return lofta([(c(r - b), z), (c(r), z + b), (c(r), z + h - b), (c(r - b), z + h), (c(hueco + b), z + h), (c(hueco), z + h - b), (c(hueco), z + b), (c(hueco + b), z)], True)
    return lofta([(c(r - b), z), (c(r), z + b), (c(r), z + h - b), (c(r - b), z + h)], False)
def tubo(pts, r, n=12, ciclo=False):
    c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = True
    s = c.splines.new("POLY"); s.points.add(len(pts) - 1); s.use_cyclic_u = ciclo
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    o = bpy.data.objects.new("t", c); S.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); return me
def resta(o, *cortes):
    bpy.context.view_layer.update(); mw = o.matrix_world.copy()
    for me in cortes:
        k = bpy.data.objects.new("k", me); S.collection.objects.link(k); k.matrix_world = mw
        md = o.modifiers.new("b", "BOOLEAN"); md.object = k; md.operation = "DIFFERENCE"; md.solver = "EXACT"
        bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
        n = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data = n
        bpy.data.objects.remove(k)
    o.data.polygons.foreach_set("use_smooth", [True] * len(o.data.polygons)); o.data.set_sharp_from_angle(angle=math.radians(35))
    return o
def mueve(me, x=0, y=0, z=0, rx=0, ry=0, rz=0):
    me.transform(Matrix.Translation((x, y, z)) @ Matrix.Rotation(rz, 4, "Z") @ Matrix.Rotation(ry, 4, "Y") @ Matrix.Rotation(rx, 4, "X")); return me
def une(ms):
    bm = bmesh.new()
    for m in ms: bm.from_mesh(m)
    me = bpy.data.meshes.new("u"); bm.to_mesh(me); bm.free(); return me

PIEZAS = {}
def pieza(n, off, t0, rot=(0, 0, 0), c=(0, 0, 0)):
    """Vacío que mueve la pieza. off: adónde va al abrirse; t0: retraso 0-1; rot: giro al abrirse; c: centro."""
    e = bpy.data.objects.new("P_" + n, None); S.collection.objects.link(e)
    e["off"] = off; e["t0"] = t0; e["rot"] = rot; e["c"] = c; e.location = c; PIEZAS[n] = e; return e

WB, DB, RB = 2.9, 3.2, .85     # carcasa
# base
p = pieza("base", (0, 0, 0), 0)
obj("base", caja(WB - .06, DB - .06, .26, RB, .07, .1), NEGRO, p)
obj("basearo", funda(WB + .01, DB + .01, RB, .3, .36, .1, .015), ORO, p)
for x in (-.95, .95):
    for y in (-1.1, 1.1): obj("pie", cil(.2, .12, 32, .03), GOMA, p, (x, y, 0))
# carcasa en dos mitades
def media(s):
    p = pieza("lado" + ("D" if s > 0 else "I"), (s * 1.75, 0, .35), .02, (0, s * .10, s * .16), (s * .7, 0, 1.4))
    o = obj("carcasa", funda(WB, DB, RB, .38, 2.62, .11, .03), ROJO, p, (-s * .7, 0, -1.4))
    hueco = caja(2.02, 2.2, 1.55, .3, .05, .52); mueve(hueco, 0, -1.6)
    fuera = caja(4, 6, 6, .05, .01, -1); mueve(fuera, -s * 2.0015, 0)
    ranuras = []
    for i in range(7): ranuras.append(mueve(caja(.09, 1, .62, .04, .01), -.6 + i * .2, 1.6, 1.5))
    resta(o, hueco, fuera, *ranuras)
    # tirador de refuerzo y tornillería interior
    for z in (.7, 1.45, 2.2): obj("torre", mueve(cil(.07, .5, 20, .01, hueco=.03), 0, 0, 0, ry=PI / 2), NEGROM, p, (s * .05 - s * .7 - (.5 if s < 0 else 0) + (0 if s > 0 else .0), 1.38, z - 1.4))
    return p
media(1); media(-1)
# cámara interior
p = pieza("camara", (0, 0, .55), .10, (0, 0, .25), (0, 0, 1.3))
o = obj("camara", funda(2.42, 2.62, .62, .42, 2.18, .035, .012), ACERO, p, (0, 0, -1.3))
resta(o, mueve(caja(1.96, 2, 1.5, .2, .04, .54), 0, -1.35))
obj("aro", funda(2.56, 2.76, .68, 2.12, 2.2, .14, .02), ACEROB, p, (0, 0, -1.3))
# resistencia
p = pieza("resistencia", (0, 0, 1.25), .18, (0, 0, -.5), (0, 0, 2.05))
pts = []
for i in range(420):
    a = i / 420 * 2 * PI * 3.6; r = .34 + .62 * i / 420; pts.append((r * math.cos(a), r * math.sin(a), 0))
obj("espiral", tubo(pts, .045), RES, p)
for k in range(3):
    a = 2 * PI * k / 3 + .4
    obj("soporte", mueve(caja(.86, .06, .035, .01, .008), .68, 0, .045), ACERO, p, rot=(0, 0, a))
    obj("patilla", cil(.03, .3, 16, .005, .06), ACEROB, p, (1.04 * math.cos(a), 1.04 * math.sin(a), 0))
for k in (0, .22):
    obj("borne", cil(.045, .34, 20, .01), BLANCO, p, (pts[-1][0] + .02, pts[-1][1] + k - .05, 0)); obj("bornem", cil(.02, .5, 16, .004), ACEROB, p, (pts[-1][0] + .02, pts[-1][1] + k - .05, 0))
# turbina de aire caliente
p = pieza("turbina", (0, 0, 1.85), .26, (0, 0, 0), (0, 0, 2.2)); g = pieza("_turbina", (0, 0, 0), 0); g.parent = p
obj("disco", cil(.86, .035, 72, .01, .1), ACERO, g); obj("cubo", cil(.16, .2, 40, .03), ACEROB, g); obj("arillo", cil(.86, .03, 72, .01, -.16, hueco=.66), ACERO, g)
for k in range(14):
    a = 2 * PI * k / 14
    ms = lofta([([(.24, -.012), (.84, -.012 + .16), (.84, .012 + .16), (.24, .012)], -.15), ([(.24, -.012), (.84, -.012 + .16), (.84, .012 + .16), (.24, .012)], .1)], False)
    obj("pala", ms, ACEROB, g, rot=(0, 0, a), liso=0)
# difusor
p = pieza("difusor", (0, 0, 2.3), .33, (0, 0, .4), (0, 0, 2.36))
n = 96; c = lambda q: [(q * math.cos(2 * PI * i / n), q * math.sin(2 * PI * i / n)) for i in range(n)]
me = lofta([(c(1.22), 0), (c(1.22), .03), (c(1.05), .05), (c(.92), .16), (c(.5), .18), (c(.13), .18), (c(.13), .15), (c(.5), .15), (c(.9), .13), (c(1.04), .02), (c(1.05), 0)], True)
o = obj("difusor", me, ALU, p); resta(o, *[mueve(cil(.05, .5, 20, .005, -.2), 1.13 * math.cos(2 * PI * k / 8), 1.13 * math.sin(2 * PI * k / 8)) for k in range(8)])
# motor
p = pieza("motor", (0, 0, 3.17), .40, (0, 0, -.3), (0, 0, 2.3))
obj("eje", cil(.05, 1.2, 24, .01, -.45), ACEROB, p)
obj("estator", une([cil(.44, .024, 64, .004, .03 * k, hueco=.3) for k in range(9)]), ACERO, p)
for k in range(8):
    a = 2 * PI * k / 8
    for j in range(6):
        obj("bobina", mueve(tubo([(.055 * math.cos(q) * 1.1, 0, .17 * math.sin(q)) for q in [2 * PI * i / 20 for i in range(20)]], .017, ciclo=True), .15 + j * .028, 0, .13, rz=PI / 2 * 0), COBRE, p, rot=(0, 0, a))
obj("rotor", cil(.13, .3, 40, .02, -.02), NEGROM, p)
for z, s in ((-.12, 1), (.33, -1)):
    o = obj("tapa", cil(.47, .07, 64, .02, z, hueco=.09), ALU, p); resta(o, *[mueve(cil(.09, .4, 20, .005, z - .15), .29 * math.cos(2 * PI * k / 6), .29 * math.sin(2 * PI * k / 6)) for k in range(6)])
for k in range(3):
    a = 2 * PI * k / 3; obj("varilla", cil(.025, .56, 16, .005, -.14), ORO, p, (.42 * math.cos(a), .42 * math.sin(a), 0))
# ventilador de refrigeración
p = pieza("fresco", (0, 0, 3.75), .47, (0, 0, 0), (0, 0, 2.65)); g = pieza("_fresco", (0, 0, 0), 0); g.parent = p
obj("cuboN", cil(.2, .16, 40, .04), NEGRO, g)
for k in range(9):
    bm = bmesh.new(); F = []
    for i in range(7):
        q = i / 6; r = .18 + .5 * q; a = .35 * q; w = .11 + .12 * q
        fila = []
        for v in (-1, 0, 1):
            an = a + v * w / r; fila.append(bm.verts.new((r * math.cos(an), r * math.sin(an), .08 + v * .05 * (1.2 - .4 * q) + .012 * (1 - v * v))))
        F.append(fila)
    for i in range(6):
        for j in range(2): bm.faces.new((F[i][j], F[i + 1][j], F[i + 1][j + 1], F[i][j + 1]))
    me = bpy.data.meshes.new("a"); bm.to_mesh(me); bm.free()
    o = obj("aspa", me, NEGRO, g, rot=(0, 0, 2 * PI * k / 9), liso=60); md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = .02; md2 = o.modifiers.new("sb", "SUBSURF"); md2.render_levels = 2; md2.levels = 1
# placa electrónica
p = pieza("placa", (0, 0, 4.6), .54, (0, 0, .35), (0, 0, 2.6))
o = obj("pcb", caja(1.9, 1.5, .05, .08, .008), PCB, p); resta(o, *[mueve(cil(.06, .4, 20, .005, -.2), x * .83, y * .63) for x in (-1, 1) for y in (-1, 1)])
for x in (-1, 1):
    for y in (-1, 1): obj("taladro", cil(.09, .06, 24, .004, -.005, hueco=.06), ORO, p, (x * .83, y * .63, 0))
for x, y, r, h, m in ((-.55, .4, .13, .38, AZUL), (-.25, .45, .10, .3, CHIP), (-.6, .08, .09, .26, AZUL), (.72, -.1, .08, .22, CHIP), (.72, .12, .08, .22, CHIP)):
    obj("cond", cil(r, h, 32, .025, .05), m, p, (x, y, 0)); obj("condt", cil(r * .8, .01, 32, .002, .05 + h), ACEROB, p, (x, y, 0))
obj("trafo", caja(.5, .42, .34, .03, .02, .05), AMAR, p, (.45, .42, 0)); obj("trafo2", caja(.58, .2, .4, .02, .015, .05), CHIP, p, (.45, .42, 0))
obj("rele", caja(.34, .26, .28, .02, .015, .05), BLANCO, p, (-.1, .08, 0)); obj("rele2", caja(.34, .26, .28, .02, .015, .05), BLANCO, p, (.28, .02, 0))
obj("cpu", caja(.34, .34, .05, .015, .008, .05), CHIP, p, (-.35, -.4, 0))
pat = []
for s in range(4):
    for i in range(9): pat.append(mueve(caja(.018, .06, .02, .004, .003), -.14 + i * .035, .19, .05) if s == 0 else None)
    base = [mueve(caja(.018, .07, .02, .004, .003), -.14 + i * .035, .2, .05) for i in range(9)]
    obj("patas", mueve(une(base), rz=s * PI / 2), ACEROB, p, (-.35, -.4, 0))
for i in range(26):
    x, y = R.uniform(-.1, .85), R.uniform(-.62, -.2); obj("smd", caja(.07, .035, .03, .005, .004, .05), R.choice((CHIP, BLANCO, AMAR, CHIP)), p, (x, y, 0), (0, 0, R.choice((0, PI / 2))))
pi = []
for i in range(34):
    x, y = R.uniform(-.85, .8), R.uniform(-.65, .6); a = R.choice((0, PI / 2, PI / 4)); L = R.uniform(.2, .6)
    x2, y2 = max(-.88, min(.88, x + L * math.cos(a))), max(-.68, min(.68, y + L * math.sin(a))); l = math.hypot(x2 - x, y2 - y)
    if l > .05: pi.append(mueve(caja(l, .014, .004, .003, .001), (x + x2) / 2, (y + y2) / 2, .0485, rz=math.atan2(y2 - y, x2 - x)))
obj("pistas", une(pi), mat("pista", (.02, .22, .08), .35, .3), p)
obj("conector", caja(.5, .16, .16, .02, .01, .05), BLANCO, p, (-.55, -.68, 0))
for i, m in enumerate((mat("cr", (.5, .01, .01), .4), mat("ca", (.7, .4, .01), .4), CHIP, mat("cb", (.02, .1, .5), .4), BLANCO)):
    x = -.73 + i * .09; q = [(x + .05 * math.sin(k / 6 + i), -.76 - .035 * k, .13 - .004 * k * k + .0 * i) for k in range(13)]; obj("cable", tubo(q, .022), m, p)
# tapa superior
p = pieza("tapa", (0, 0, 5.15), .62, (-.10, 0, 0), (0, 0, 3.0))
c2 = lambda k: contorno(WB - 2 * k, DB - 2 * k, max(RB - k, .02))
obj("tapa", lofta([(c2(.1), -.36), (c2(0), -.34), (c2(0), .02), (c2(.05), .14), (c2(.16), .22), (c2(.32), .25), (c2(.34), .17), (c2(.2), .1), (c2(.11), 0), (c2(.11), -.34)], True), ROJO, p)
obj("tapaN", lofta([(c2(.3), .16), (c2(.3), .24), (c2(.33), .255)], False), NEGRO, p)
obj("tapaaro", funda(WB + .01, DB + .01, RB, -.385, -.33, .1, .015), ORO, p)
# cristal con pantalla
p = pieza("cristal", (0, 0, 5.8), .70, (-.22, 0, 0), (0, -.25, 3.27))
obj("cristal", caja(1.7, 1.5, .035, .3, .012), mat("cristalN", (.004, .004, .005), .05, 0, coat=1), p)
def texto(s, t, x, y, m=LUZP):
    c = bpy.data.curves.new("tx", "FONT"); c.body = s; c.size = t; c.align_x = "CENTER"; c.align_y = "CENTER"; c.extrude = .001
    o = bpy.data.objects.new("tx", c); S.collection.objects.link(o); c.materials.append(m); o.parent = p; o.location = (x, y, .037)
texto("180°", .36, -.40, .2); texto("12:00", .27, .42, .2)
for i in range(5):
    x = -.6 + i * .3; obj("icono", cil(.085, .002, 40, .0005, .036, hueco=.072), LUZP, p, (x, -.25, 0)); texto(("+", "-", "o", "x", "=")[i], .11, x, -.25)
obj("tecla", cil(.13, .002, 48, .0005, .036, hueco=.11), LUZP, p, (0, -.56, 0)); obj("tecla2", caja(.018, .09, .003, .005, .0005, .036), LUZP, p, (0, -.52, 0))
# cajón
p = pieza("cajon", (0, -2.0, 0), .05, (0, 0, 0), (0, -.03, 1.25))
Z = -1.25
obj("olla", funda(1.86, 2.35, .42, .58 + Z, 1.72 + Z, .05, .012, fondo=True), ANTI, p, (0, .1, 0))
fr = obj("frente", mueve(caja(1.98, 1.5, .2, .28, .07), 0, -1.42, 1.28 + Z, rx=PI / 2), ROJO, p)
resta(fr, mueve(caja(1.2, .62, .6, .16, .01), 0, -1.2, 1.5 + Z, rx=PI / 2))
obj("marco", mueve(funda(1.26, .68, .19, 0, .05, .05, .012), 0, -1.6, 1.5 + Z, rx=PI / 2), ORO, p)
obj("ventana", mueve(caja(1.2, .62, .03, .16, .008), 0, -1.53, 1.5 + Z, rx=PI / 2), VID, p)
# asa
asa = [(-.5, -1.58, .86 + Z), (-.5, -1.95, .86 + Z), (-.42, -2.03, .86 + Z), (.42, -2.03, .86 + Z), (.5, -1.95, .86 + Z), (.5, -1.58, .86 + Z)]
obj("asa", tubo(asa, .085), NEGRO, p); obj("asao", tubo([(-.3, -2.03, .86 + Z), (.3, -2.03, .86 + Z)], .09), ORO, p)
# rejilla
p = pieza("rejilla", (0, -2.0, 1.45), .12, (.12, 0, .1), (0, -.1, .8))
o = obj("rejilla", caja(1.66, 2.12, .05, .35, .015), ANTI, p)
ag = []
for i in range(-4, 5):
    for j in range(-5, 6):
        if abs(i) + abs(j) < 8: ag.append(mueve(caja(.085, .12, .3, .04, .004, -.15), i * .165, j * .175))
resta(o, une(ag))
obj("aro2", funda(1.72, 2.18, .38, -.01, .08, .04, .012), ANTI, p)
# patatas
CX = [(.0, -2.0, 1.75)]
for i in range(54):
    L = R.uniform(.62, 1.05); g = R.uniform(.10, .13)
    me = caja(L, g, g, .025, .02, -g / 2); bm = bmesh.new(); bm.from_mesh(me); cv = R.uniform(-.14, .14)
    for v in bm.verts: v.co.z += cv * (v.co.x / L * 2) ** 2 * L * .5; v.co.y += .01 * math.sin(9 * v.co.x + i)
    bm.to_mesh(me); bm.free()
    capa = i // 12; x, y = R.uniform(-.48, .48), R.uniform(-.68, .62)
    c0 = Vector((x, y - .1, .95 + capa * .15 + R.uniform(0, .05)))
    a = R.uniform(0, PI)
    p = pieza("pat%02d" % i, (x * .9, -2.0 + (y) * .35, 2.35 + capa * .30 + R.uniform(-.1, .35)), .16 + .10 * R.random(), (R.uniform(-1.6, 1.6), R.uniform(-1.6, 1.6), R.uniform(-1.5, 1.5)), c0)
    obj("pat", me, PAT, p, rot=(R.uniform(-.15, .15), R.uniform(-.2, .2), a))
# tornillos, arandelas y muelles
def tornillo():
    o = cil(.075, .05, 24, .015, 0); q = cil(.03, .28, 14, .004, -.27); k = caja(.085, .014, .02, .004, .002, .036); return o, q, k
for i in range(18):
    a = 2 * PI * (i * .381966); z0 = (2.45, 2.75, .5)[i % 3]; r0 = 1.0
    dz = R.uniform(.3, 4.6); rr = R.uniform(1.7, 2.35)
    c0 = Vector((r0 * math.cos(a), r0 * math.sin(a) * 1.1, z0))
    off = (rr * math.cos(a) - c0.x, rr * math.sin(a) - c0.y, 1.0 + dz - z0 + 1.0)
    p = pieza("tor%02d" % i, off, .1 + .5 * R.random(), (R.uniform(-4, 4), R.uniform(-4, 4), R.uniform(-4, 4)), c0)
    if i % 3 == 2: obj("arandela", cil(.11, .025, 32, .006, 0, hueco=.055), ACEROB, p)
    elif i % 6 == 1: obj("muelle", tubo([(.07 * math.cos(k * .5), .07 * math.sin(k * .5), k * .0045) for k in range(90)], .012), ACEROB, p, (0, 0, -.2))
    else:
        for m_ in tornillo(): obj("tornillo", m_, ACERO if i % 2 else ORO, p)
    p["peq"] = 1

# ---------- mesa, entorno y luces ----------
m = bpy.data.materials.new("mesa"); m.use_nodes = True; t = m.node_tree; b = t.nodes["Principled BSDF"]
c = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (.09, .09, .09); t.links.new(c.outputs["Object"], mp.inputs["Vector"])
def img(n, nc):
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(W + n); i.image.pack(); i.extension = "REPEAT"
    if nc: i.image.colorspace_settings.name = "Non-Color"
    t.links.new(mp.outputs["Vector"], i.inputs["Vector"]); return i
t.links.new(img("mad.jpg", 0).outputs["Color"], b.inputs["Base Color"])
ro = t.nodes.new("ShaderNodeMath"); ro.operation = "MULTIPLY"; ro.inputs[1].default_value = .62; t.links.new(img("mad_r.jpg", 1).outputs["Color"], ro.inputs[0]); t.links.new(ro.outputs[0], b.inputs["Roughness"])
nm = t.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = .5; t.links.new(img("mad_n.jpg", 1).outputs["Color"], nm.inputs["Color"]); t.links.new(nm.outputs["Normal"], b.inputs["Normal"])
b.inputs["Coat Weight"].default_value = .25; b.inputs["Coat Roughness"].default_value = .15
obj("mesa", cil(7.5, .4, 128, .08, -.4), m, None)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes["Background"]
e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(W + "env.hdr"); e.image.pack()
tc = t.nodes.new("ShaderNodeTexCoord"); mp = t.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, math.radians(70))
t.links.new(tc.outputs["Generated"], mp.inputs["Vector"]); t.links.new(mp.outputs["Vector"], e.inputs["Vector"])
hs = t.nodes.new("ShaderNodeMix"); hs.data_type = "RGBA"; hs.blend_type = "MULTIPLY"; hs.inputs["Factor"].default_value = 1; hs.inputs["B"].default_value = (1, .78, .58, 1)
t.links.new(e.outputs["Color"], hs.inputs["A"]); t.links.new(hs.outputs["Result"], bg.inputs["Color"]); bg.inputs["Strength"].default_value = .36
def luz(n, loc, tam, pot, col, mira=(0, 0, 3)):
    l = bpy.data.lights.new(n, "AREA"); l.shape = "RECTANGLE"; l.size, l.size_y = tam; l.energy = pot; l.color = col
    o = bpy.data.objects.new(n, l); S.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(mira) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); o.visible_camera = False; return o
luz("clave", (-8, -9, 12), (5, 7), 2600, (1, .93, .84)); luz("contra", (9, 7, 9), (2.5, 9), 2600, (1, .72, .42)); luz("contra2", (-9, 8, 6), (2, 9), 1500, (.62, .78, 1)); luz("relleno", (8, -10, 4), (6, 6), 700, (1, .9, .8))
l = bpy.data.lights.new("calor", "POINT"); l.energy = 0; l.color = (1, .25, .04); l.shadow_soft_size = .5; o = bpy.data.objects.new("calor", l); S.collection.objects.link(o); o.parent = PIEZAS["resistencia"]; o.location = (0, 0, -.25)
cam = bpy.data.cameras.new("cam"); oc = bpy.data.objects.new("cam", cam); S.collection.objects.link(oc); S.camera = oc; cam.lens = 52; cam.sensor_fit = "VERTICAL"; cam.sensor_height = 36
cam.dof.use_dof = True
S.render.engine = "CYCLES"; S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"
bpy.ops.wm.save_as_mainfile(filepath=W + "escena.blend", compress=True); print("ESCENA OK", len(bpy.data.objects))
