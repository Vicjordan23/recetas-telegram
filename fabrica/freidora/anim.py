"""Anima y dibuja. python anim.py SALIDA ESCALA MUESTRAS inicio:fin:paso [k/n]   (30 fotogramas por segundo)"""
import bpy, math, os, sys
from mathutils import Vector
W = os.path.abspath(os.environ.get("FREI_W", "w/")) + "/"
sal, esc, mu, ran = sys.argv[1], float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
bpy.ops.wm.open_mainfile(filepath=W + "escena.blend"); S = bpy.context.scene
FPS, DUR = 30, 20.0; N = int(FPS * DUR)
S.render.fps = FPS; S.frame_start = 0; S.frame_end = N
def suave(x): x = max(0., min(1., x)); return x * x * x * (x * (6 * x - 15) + 10)
def golpe(x):
    """Sale rápido y se pasa un poco antes de quedarse."""
    x = max(0., min(1., x)); return 1 - (1 - x) ** 3 * math.cos(x * 4.2) if x < 1 else 1.
T0, T1, C0, C1 = .6, 2.9, 14.4, 16.4       # abrir y cerrar
def abre(t, t0):
    ta = T0 + t0 * 1.0; tc = C1 - .8 - t0 * 1.1
    return golpe((t - ta) / 1.25) * (1 - suave((t - tc) / .8))
def spline(ks, t):
    """Hermite monótona entre tiempos clave: la cámara no da tirones."""
    if t <= ks[0][0]: return ks[0][1]
    if t >= ks[-1][0]: return ks[-1][1]
    i = max(j for j in range(len(ks) - 1) if ks[j][0] <= t); s = [(ks[j + 1][1] - ks[j][1]) / (ks[j + 1][0] - ks[j][0]) for j in range(len(ks) - 1)]
    def m(j):
        if j == 0: return s[0] * .6
        if j == len(ks) - 1: return s[-1] * .6
        return 0 if s[j - 1] * s[j] <= 0 else 2 * s[j - 1] * s[j] / (s[j - 1] + s[j])
    h = ks[i + 1][0] - ks[i][0]; u = (t - ks[i][0]) / h
    return (2*u**3-3*u*u+1)*ks[i][1] + (u**3-2*u*u+u)*h*m(i) + (-2*u**3+3*u*u)*ks[i+1][1] + (u**3-u*u)*h*m(i+1)
#        t     az   elev dist  z
CAM = [(0.0, -118, 13, 11.5, 1.55), (.7, -110, 14, 10.6, 1.6), (2.9, -62, 15, 21.0, 4.3), (5.2, -5, 22, 12.0, 7.3), (7.6, 75, 6, 9.0, 5.9),
       (10.1, 165, 14, 9.6, 4.1), (12.3, 243, 27, 10.3, 2.1), (14.3, 262, 14, 20.5, 4.1), (16.6, 290, 13, 11.5, 1.6), (18.2, 294, 27, 11.6, 1.3), (20., 300, 29, 11.0, 1.2)]
RADIO = [(0., 0.), (11., 0.), (12.3, -1.5), (13.6, -.6), (16.6, -.1), (18.2, -1.2), (20., -1.25)]   # el foco se va al cajón
piezas = [o for o in bpy.data.objects if o.name.startswith("P_") and not o.name.startswith("P__")]
cam = S.camera; cal = bpy.data.lights["calor"]; em = bpy.data.materials["resistencia"].node_tree.nodes["Principled BSDF"].inputs["Emission Strength"]
for f in range(-1, N + 2):
    t = f / FPS
    saca = suave((t - 16.7) / 1.2) * 1.45          # al final se abre el cajón
    for i, o in enumerate(piezas):
        e = abre(t, o["t0"]); c = Vector(o["c"]); q = 1.0 if "peq" in o else .22
        flota = Vector((.05 * math.sin(t * 1.3 + i), .05 * math.cos(t * 1.1 + i * 2), .06 * math.sin(t * 1.6 + i * 1.7))) * e
        tem = .012 * math.sin(t * 95 + i) * max(0, 1 - abs(t - .45) / .28)   # tiembla antes de abrirse
        p = c + Vector(o["off"]) * e + flota + Vector((tem, tem * .6, 0))
        if o.name[2:] in ("cajon", "rejilla") or o.name.startswith("P_pat"): p.y -= saca
        o.location = p; r = o["rot"]; w = .05 * e if "peq" not in o else .5 * e
        o.rotation_euler = (r[0] * e + w * math.sin(t * .9 + i), r[1] * e + w * math.sin(t * .8 + i * 2), r[2] * e + w * q * math.sin(t * .7 + i * 3))
        o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        if "peq" in o:   # dentro de la freidora montada no se ven
            o.scale = (max(.01, min(1, e * 4)),) * 3; o.keyframe_insert("scale", frame=f)
    for n, v in (("P__turbina", 7.), ("P__fresco", -9.)):
        o = bpy.data.objects[n]; o.rotation_euler = (0, 0, v * t); o.keyframe_insert("rotation_euler", frame=f)
    ca = suave((t - 4.2) / 3.0) * (1 - suave((t - 14.6) / 1.2)); em.default_value = 1.5 * ca; cal.energy = 55 * ca
    em.keyframe_insert("default_value", frame=f); cal.keyframe_insert("energy", frame=f)
    az, el, d, z = (math.radians(spline([(k[0], k[1]) for k in CAM], t)), math.radians(spline([(k[0], k[2]) for k in CAM], t)), spline([(k[0], k[3]) for k in CAM], t), spline([(k[0], k[4]) for k in CAM], t))
    mira = Vector((0, spline(RADIO, t), z)); cam.location = mira + Vector((math.cos(az) * math.cos(el), math.sin(az) * math.cos(el), math.sin(el))) * d
    cam.rotation_euler = (mira - cam.location).to_track_quat("-Z", "Y").to_euler("XYZ", cam.rotation_euler)
    cam.data.dof.focus_distance = d - .5; cam.data.dof.aperture_fstop = .28
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f); cam.data.keyframe_insert("dof.focus_distance", frame=f) if 0 else None
r = S.render; r.resolution_x, r.resolution_y = 1080, 1920; r.resolution_percentage = int(esc * 100); r.image_settings.file_format = "JPEG"; r.image_settings.quality = 95
r.use_motion_blur = True; r.motion_blur_shutter = .4; r.use_persistent_data = True
cy = S.cycles; cy.samples = mu; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .03; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; cy.max_bounces = 7; cy.transmission_bounces = 5; cy.sample_clamp_indirect = 4
if ran == "marcas":      # dónde cae cada pieza en la imagen, para los rótulos
    import json; from bpy_extras.object_utils import world_to_camera_view as w2c
    Q = {"cristal": (0, 0, 0), "placa": (.7, 0, .2), "fresco": (0, 0, .1), "motor": (0, 0, .15), "turbina": (0, 0, 0), "resistencia": (0, 0, 0), "rejilla": (0, 0, 0), "cajon": (0, -1.6, 0), "pat05": (0, 0, 0), "difusor": (0, 0, .1)}
    d = {k: [] for k in Q}
    for f in range(N):
        S.frame_set(f)
        for k, v in Q.items(): q = w2c(S, cam, bpy.data.objects["P_" + k].matrix_world @ Vector(v)); d[k].append((round(q.x, 4), round(1 - q.y, 4), round(q.z, 2)))
    json.dump(d, open(sal, "w")); sys.exit()
if os.path.exists(ran): fs = [int(x) for x in open(ran).read().split()]      # una lista de fotogramas sueltos
else: a, b, s = map(int, ran.split(":")); fs = list(range(a, min(b, N), s))
if len(sys.argv) > 5: k, n = map(int, sys.argv[5].split("/")); fs = fs[k::n]
os.makedirs(sal, exist_ok=True)
for f in fs:
    S.frame_set(f); t = f / FPS; cam.data.dof.focus_distance = spline([(x[0], x[3]) for x in CAM], t) - .6
    r.filepath = os.path.join(os.path.abspath(sal), f"{f:04d}.jpg"); bpy.ops.render.render(write_still=True); print("HECHO", f, flush=True)
