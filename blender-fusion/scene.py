"""Blender scene for one Blend It video: two items drop into a glass kitchen blender, it blends them into a
swirl, flashes, the jar lifts away and the fused result spins on the base.

    blender -b --factory-startup --python blender-fusion/scene.py -- <id> <outdir> [first last]

Everything (models, materials, lights, animation) is built here in code. 30 fps, frames 1..FRAMES.
"""

from __future__ import annotations

import json
import math
import random
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Vector

HERE = Path(__file__).resolve().parent
COMBOS = json.loads((HERE / "combos.json").read_text(encoding="utf-8"))
FPS = 30
FRAMES = 480
T = {"a": 14, "a_land": 32, "b": 58, "b_land": 76, "lid": 98, "lid_on": 108, "blend": 112, "flash": 285, "lift": 288, "pop": 296, "pop_end": 322}
BASE_Z = 0.92        # top of the motor base
JAR_H = 1.5
rng = random.Random(7)


# ====================================================================== helpers
def hexc(h, a=1.0):
    h = h.lstrip("#")
    srgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in srgb]
    return (*lin, a)


_mats = {}


def mat(name, color="#ffffff", rough=0.5, metal=0.0, trans=0.0, ior=1.45, emit=None, emit_str=0.0, coat=0.0, sss=0.0, noise_bump=0.0, noise_scale=40.0, color2=None, mix_scale=6.0):
    if name in _mats:
        return _mats[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = hexc(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    p.inputs["IOR"].default_value = ior
    if trans:
        # see-through glass: transparent (tinted) mixed with a crisp gloss by fresnel, so what's inside stays visible
        out = nt.nodes["Material Output"]
        tr = nt.nodes.new("ShaderNodeBsdfTransparent")
        tr.inputs["Color"].default_value = hexc(color)
        gl = nt.nodes.new("ShaderNodeBsdfGlossy")
        gl.inputs["Roughness"].default_value = max(0.02, rough)
        gl.inputs["Color"].default_value = (1, 1, 1, 1)
        lw = nt.nodes.new("ShaderNodeLayerWeight")
        lw.inputs["Blend"].default_value = 0.08 if ior < 2 else 0.3
        mx = nt.nodes.new("ShaderNodeMixShader")
        add = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(lw.outputs["Fresnel"], mx.inputs["Fac"])
        nt.links.new(tr.outputs[0], mx.inputs[1])
        nt.links.new(gl.outputs[0], mx.inputs[2])
        # a faint body colour so water / ice / gems read as solid things
        body = nt.nodes.new("ShaderNodeBsdfPrincipled")
        body.inputs["Base Color"].default_value = hexc(color)
        body.inputs["Roughness"].default_value = 0.1
        mx2 = nt.nodes.new("ShaderNodeMixShader")
        mx2.inputs["Fac"].default_value = 0.0 if name == "jarglass" else (0.35 if ior < 2 else 0.15)
        nt.links.new(mx.outputs[0], mx2.inputs[1])
        nt.links.new(body.outputs[0], mx2.inputs[2])
        nt.links.new(mx2.outputs[0], out.inputs["Surface"])
        for attr, val in (("surface_render_method", "BLENDED"), ("use_transparency_overlap", True), ("use_transparent_shadow", True), ("use_backface_culling", False)):
            try:
                setattr(m, attr, val)
            except Exception:  # noqa: BLE001
                pass
        del add
    if coat:
        p.inputs["Coat Weight"].default_value = coat
    if sss:
        p.inputs["Subsurface Weight"].default_value = sss
    if emit:
        p.inputs["Emission Color"].default_value = hexc(emit)
        p.inputs["Emission Strength"].default_value = emit_str
    if color2:  # two-colour noise marbling (swirled smoothie, crust spots, sand grains)
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = mix_scale
        tex.inputs["Detail"].default_value = 6
        ramp = nt.nodes.new("ShaderNodeValToRGB")
        ramp.color_ramp.elements[0].color = hexc(color)
        ramp.color_ramp.elements[1].color = hexc(color2)
        ramp.color_ramp.elements[0].position = 0.42
        ramp.color_ramp.elements[1].position = 0.58
        nt.links.new(tex.outputs["Fac"], ramp.inputs["Fac"])
        nt.links.new(ramp.outputs["Color"], p.inputs["Base Color"])
    if noise_bump:
        tex = nt.nodes.new("ShaderNodeTexNoise")
        tex.inputs["Scale"].default_value = noise_scale
        tex.inputs["Detail"].default_value = 8
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = noise_bump
        nt.links.new(tex.outputs["Fac"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], p.inputs["Normal"])
    _mats[name] = m
    return m


def link(ob, parent=None):
    if parent is not None:
        ob.parent = parent
    return ob


def setmat(ob, m):
    ob.data.materials.clear()
    ob.data.materials.append(m)
    return ob


def smooth(ob):
    for p in ob.data.polygons:
        p.use_smooth = True
    return ob


def empty(name, loc=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(e)
    e.location = loc
    return link(e, parent)


def prim(kind, m, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1), sm=True, bevel=0.0, **kw):
    fn = {"cube": bpy.ops.mesh.primitive_cube_add, "cyl": bpy.ops.mesh.primitive_cylinder_add, "sphere": bpy.ops.mesh.primitive_uv_sphere_add,
          "ico": bpy.ops.mesh.primitive_ico_sphere_add, "cone": bpy.ops.mesh.primitive_cone_add, "torus": bpy.ops.mesh.primitive_torus_add}[kind]
    fn(location=loc, rotation=rot, **kw)
    ob = bpy.context.active_object
    ob.scale = scale
    setmat(ob, m)
    if sm:
        smooth(ob)
    if bevel:
        b = ob.modifiers.new("bevel", "BEVEL")
        b.width, b.segments = bevel, 3
        b.limit_method = "ANGLE"
    return link(ob, parent)


def mesh_ob(name, verts, faces, m, parent=None, sm=False, solid=0.0):
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    me.update()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    setmat(ob, m)
    if sm:
        smooth(ob)
    if solid:
        s = ob.modifiers.new("solid", "SOLIDIFY")
        s.thickness = solid
    return link(ob, parent)


def lathe(name, profile, m, parent=None, seg=48):
    """profile = [(r, z), ...] rotated around Z."""
    verts, faces = [], []
    n = len(profile)
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for r, z in profile:
            verts.append((r * math.cos(a), r * math.sin(a), z))
    for i in range(seg):
        j = (i + 1) % seg
        for k in range(n - 1):
            faces.append((i * n + k, j * n + k, j * n + k + 1, i * n + k + 1))
    ob = mesh_ob(name, verts, faces, m, parent, sm=True)
    return ob


def displace(ob, strength=0.05, size=0.3, subdiv=2):
    if subdiv:
        s = ob.modifiers.new("sub", "SUBSURF")
        s.levels = s.render_levels = subdiv
    tex = bpy.data.textures.new(f"cl_{ob.name}", "CLOUDS")
    tex.noise_scale = size
    d = ob.modifiers.new("disp", "DISPLACE")
    d.texture, d.strength = tex, strength
    return ob


def subsurf(ob, n=2):
    s = ob.modifiers.new("sub", "SUBSURF")
    s.levels = s.render_levels = n
    return ob


def key(ob, path, frame, value, interp=None):
    setattr(ob, path, value)
    ob.keyframe_insert(path, frame=frame)
    if interp and ob.animation_data and ob.animation_data.action:
        for fc in ob.animation_data.action.fcurves:
            if fc.data_path == path:
                for kp in fc.keyframe_points:
                    if int(kp.co[0]) == frame:
                        kp.interpolation = interp


# ====================================================================== items (each fits in r 0.42, h 0.6, origin at its base)
def hull(root, m_hull, m_deck, L=0.46, Wd=0.2, D=0.16):
    me = bpy.data.meshes.new("hull")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=1)
    for v in bm.verts:
        v.co.x *= L
        v.co.y *= Wd * (1 - 0.55 * max(0, v.co.x) ** 2)
        v.co.z *= D
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z > 0.001], context="VERTS")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("hull", me)
    bpy.context.collection.objects.link(ob)
    setmat(ob, m_hull)
    smooth(ob)
    s = ob.modifiers.new("solid", "SOLIDIFY")
    s.thickness = 0.015
    ob.location.z = D
    link(ob, root)
    deck = prim("cyl", m_deck, root, loc=(0, 0, D - 0.004), scale=(L * 0.96, Wd * 0.9, 0.006), vertices=48)
    return ob, deck


def it_pizza(root):
    crust = mat("crust", "#D9A35B", rough=0.75, noise_bump=0.4, color2="#B87B3A", mix_scale=12)
    cheese = mat("cheese", "#F6C445", rough=0.35, sss=0.15, color2="#F2A33A", mix_scale=9)
    pep = mat("pepperoni", "#B3261E", rough=0.4, coat=0.4, noise_bump=0.2)
    basil = mat("basil", "#2E8B3D", rough=0.5)
    prim("cyl", crust, root, loc=(0, 0, 0.035), scale=(0.42, 0.42, 0.035), vertices=64, bevel=0.02)
    prim("cyl", cheese, root, loc=(0, 0, 0.07), scale=(0.37, 0.37, 0.012), vertices=64)
    for i in range(8):
        a, r = i * 2.4, 0.08 + 0.26 * ((i * 37) % 10) / 10
        prim("cyl", pep, root, loc=(r * math.cos(a), r * math.sin(a), 0.085), scale=(0.055, 0.055, 0.006), vertices=24)
    for i in range(4):
        a = i * 1.7 + 0.5
        prim("sphere", basil, root, loc=(0.2 * math.cos(a), 0.2 * math.sin(a), 0.09), scale=(0.04, 0.02, 0.006), segments=12, ring_count=6)
    return ["#D9A35B", "#F6C445", "#B3261E", "#2E8B3D"]


def it_boat(root, house=False):
    h, _ = hull(root, mat("hullwhite", "#F4F1EA", rough=0.3, coat=0.5), mat("deckwood", "#A0703C", rough=0.6, noise_bump=0.3, noise_scale=80))
    prim("cube", mat("hullstripe", "#C8102E", rough=0.3), root, loc=(0, 0, 0.13), scale=(0.4, 0.002, 0.012))
    if not house:
        prim("cyl", mat("mast", "#6B4A2A", rough=0.6), root, loc=(0.02, 0, 0.36), scale=(0.012, 0.012, 0.22), vertices=12)
        sail = mesh_ob("sail", [(0.03, 0, 0.18), (0.03, 0, 0.56), (0.3, 0, 0.18)], [(0, 1, 2)], mat("sail", "#FFFFFF", rough=0.6, sss=0.2), root, solid=0.004)
        sail.rotation_euler.z = 0.05
    return ["#F4F1EA", "#C8102E", "#A0703C", "#3A7BD5"]


def it_water(root, scale=1.0):
    w = mat("water", "#7CC6FF", rough=0.02, trans=1.0, ior=1.33)
    me = bpy.data.meshes.new("drop")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=0.24)
    for v in bm.verts:
        if v.co.z > 0:
            f = max(0.0, 1 - v.co.z / 0.24)
            v.co.x *= f ** 0.7
            v.co.y *= f ** 0.7
            v.co.z *= 1.9
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("drop", me)
    bpy.context.collection.objects.link(ob)
    setmat(ob, w)
    smooth(ob)
    ob.location.z = 0.24
    ob.scale = (scale, scale, scale)
    link(ob, root)
    return ["#2E86DE", "#7CC6FF", "#BDE6FF", "#1B5FA8"]


def it_sand(root):
    s = mat("sand", "#E3C27A", rough=0.9, noise_bump=0.6, noise_scale=120, color2="#C9A35F", mix_scale=30)
    c = prim("cone", s, root, loc=(0, 0, 0.17), scale=(1, 1, 1), radius1=0.4, radius2=0.03, depth=0.34, vertices=48)
    displace(c, 0.035, 0.12, 2)
    return ["#E3C27A", "#C9A35F", "#F2DCA0", "#B08A4A"]


def it_house(root, s=1.0):
    wall = mat("wall", "#F2E6D0", rough=0.7, noise_bump=0.1)
    roof = mat("roof", "#B5442E", rough=0.55, noise_bump=0.3, noise_scale=60)
    door = mat("door", "#6B3E26", rough=0.5)
    win = mat("window", "#FFD27A", rough=0.2, emit="#FFC861", emit_str=3.0)
    z0 = 0
    prim("cube", wall, root, loc=(0, 0, z0 + 0.15 * s), scale=(0.26 * s, 0.2 * s, 0.15 * s), bevel=0.01)
    # gable roof: a prism with the ridge along X, overhanging the walls
    Lx, Wy, zb, zt = 0.3 * s, 0.24 * s, z0 + 0.3 * s, z0 + 0.5 * s
    mesh_ob("roof", [(-Lx, -Wy, zb), (Lx, -Wy, zb), (Lx, 0, zt), (-Lx, 0, zt), (-Lx, Wy, zb), (Lx, Wy, zb)],
            [(0, 1, 2, 3), (3, 2, 5, 4), (0, 3, 4), (1, 5, 2), (0, 4, 5, 1)], roof, root, solid=0.02)
    prim("cube", door, root, loc=(0.06 * s, -0.201 * s, z0 + 0.08 * s), scale=(0.045 * s, 0.004, 0.08 * s))
    for x in (-0.14, 0.17):
        prim("cube", win, root, loc=(x * s, -0.201 * s, z0 + 0.18 * s), scale=(0.045 * s, 0.004, 0.04 * s))
    prim("cube", roof, root, loc=(-0.13 * s, 0.05 * s, z0 + 0.46 * s), scale=(0.03 * s, 0.03 * s, 0.07 * s))
    return ["#F2E6D0", "#B5442E", "#FFD27A", "#6B3E26"]


def it_fire(root, scale=1.0):
    outer = mat("flame_o", "#FF5A1F", emit="#FF5A1F", emit_str=14.0, rough=1)
    inner = mat("flame_i", "#FFD23F", emit="#FFE27A", emit_str=22.0, rough=1)
    for m, sc, z in ((outer, 1.0, 0), (inner, 0.6, 0.0)):
        me = bpy.data.meshes.new("flame")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=24, radius=0.2 * sc)
        for v in bm.verts:
            if v.co.z > 0:
                f = max(0.0, 1 - v.co.z / (0.2 * sc))
                v.co.x *= f ** 0.55
                v.co.y *= f ** 0.55
                v.co.z *= 2.6
                v.co.x += 0.04 * sc * math.sin(v.co.z * 18)
        bm.to_mesh(me)
        bm.free()
        ob = bpy.data.objects.new("flame", me)
        bpy.context.collection.objects.link(ob)
        setmat(ob, m)
        smooth(ob)
        ob.location.z = 0.2 * sc + z
        ob.scale = (scale, scale, scale)
        link(ob, root)
        for f in range(1, FRAMES + 1, 4):  # flicker
            ob.scale = (scale * (1 + 0.06 * math.sin(f * 0.9 + sc)), scale * (1 + 0.06 * math.cos(f * 1.1)), scale * (1 + 0.1 * math.sin(f * 0.7)))
            ob.keyframe_insert("scale", frame=f)
    L = bpy.data.lights.new("firelight", "POINT")
    L.energy, L.color = 60, (1.0, 0.45, 0.15)
    lo = bpy.data.objects.new("firelight", L)
    bpy.context.collection.objects.link(lo)
    lo.location.z = 0.25
    link(lo, root)
    return ["#FF5A1F", "#FFD23F", "#FF8C1A", "#C21807"]


def it_coal(root):
    c = prim("ico", mat("coal", "#1C1C1E", rough=0.45, metal=0.2, noise_bump=0.6, noise_scale=30), root, loc=(0, 0, 0.22), subdivisions=3, radius=0.22)
    displace(c, 0.07, 0.25, 1)
    c.scale = (1.15, 0.95, 0.9)
    return ["#1C1C1E", "#3A3A3D", "#555558", "#0D0D0E"]


def it_anvil(root):
    st = mat("anvil", "#4B4F57", rough=0.35, metal=1.0, noise_bump=0.15)
    prim("cube", st, root, loc=(0, 0, 0.05), scale=(0.22, 0.14, 0.05), bevel=0.01)
    prim("cube", st, root, loc=(0, 0, 0.16), scale=(0.11, 0.08, 0.07), bevel=0.01)
    prim("cube", st, root, loc=(0.02, 0, 0.28), scale=(0.24, 0.11, 0.06), bevel=0.01)
    prim("cone", st, root, loc=(-0.3, 0, 0.29), rot=(0, -math.pi / 2, 0), radius1=0.07, radius2=0.0, depth=0.16, vertices=24)
    return ["#4B4F57", "#7A7F88", "#2B2E33", "#9AA0A8"]


def it_milk(root):
    white = mat("carton", "#F7F7F2", rough=0.45)
    blue = mat("cartonblue", "#2F6FDB", rough=0.4)
    prim("cube", white, root, loc=(0, 0, 0.2), scale=(0.15, 0.15, 0.2), bevel=0.006)
    prim("cube", blue, root, loc=(0, 0, 0.17), scale=(0.152, 0.152, 0.07))
    top = prim("cyl", white, root, loc=(0, 0, 0.44), rot=(0, math.pi / 2, 0), scale=(0.06, 0.15, 0.15), vertices=3, sm=False)
    top.rotation_euler = (math.pi / 2, 0, 0)
    top.scale = (0.15, 0.06, 0.15)
    top.rotation_euler = (0, math.pi / 2, math.pi / 2)
    prim("cyl", blue, root, loc=(0.06, -0.05, 0.47), scale=(0.03, 0.03, 0.015), vertices=16)
    return ["#F7F7F2", "#FFFFFF", "#2F6FDB", "#E8EEF8"]


def it_ice(root, n=1):
    ice = mat("ice", "#CFF4FF", rough=0.04, trans=1.0, ior=1.31)
    pos = [(0, 0, 0.16)] if n == 1 else [(-0.13, -0.05, 0.12), (0.13, 0.06, 0.12)]
    for p in pos:
        c = prim("cube", ice, root, loc=p, rot=(0.1, 0.2, rng.uniform(0, 1)), scale=(0.15 if n == 1 else 0.11,) * 3, bevel=0.025, sm=False)
    return ["#CFF4FF", "#9ADFF5", "#FFFFFF", "#6CC3E6"]


def it_cloud(root):
    cl = mat("cloud", "#FFFFFF", rough=1.0, sss=0.5, emit="#EAF4FF", emit_str=0.3)
    for x, y, z, r in ((0, 0, 0.2, 0.17), (0.18, 0, 0.16, 0.12), (-0.18, 0.02, 0.15, 0.13), (0.08, 0.06, 0.3, 0.12), (-0.08, -0.05, 0.28, 0.11), (0.3, 0.02, 0.12, 0.08), (-0.3, 0, 0.11, 0.08)):
        prim("sphere", cl, root, loc=(x, y, z), scale=(r, r, r * 0.9), segments=24, ring_count=12)
    return ["#FFFFFF", "#DCE9F7", "#B8CDE6", "#F2F7FF"]


def it_grapes(root):
    g = mat("grape", "#5B2A86", rough=0.15, coat=0.8, sss=0.2, color2="#7A3FB0", mix_scale=3)
    k = 0
    for layer, (n, rr, z) in enumerate(((6, 0.16, 0.42), (5, 0.12, 0.31), (4, 0.08, 0.2), (2, 0.04, 0.1))):
        for i in range(n):
            a = 2 * math.pi * i / n + layer
            prim("sphere", g, root, loc=(rr * math.cos(a), rr * math.sin(a), z), scale=(0.075, 0.075, 0.085), segments=20, ring_count=12)
            k += 1
    prim("cyl", mat("stem", "#5C4024", rough=0.7), root, loc=(0, 0, 0.53), rot=(0.3, 0, 0), scale=(0.012, 0.012, 0.07), vertices=8)
    prim("sphere", mat("leaf", "#3E8E41", rough=0.5), root, loc=(0.07, 0, 0.55), scale=(0.1, 0.05, 0.008), segments=16, ring_count=8)
    return ["#5B2A86", "#7A3FB0", "#3E8E41", "#2E1446"]


def it_sun(root):
    s = mat("sun", "#FFB703", emit="#FFB703", emit_str=10.0)
    prim("sphere", s, root, loc=(0, 0, 0.27), scale=(0.19, 0.19, 0.19), segments=32, ring_count=16)
    for i in range(12):
        a = 2 * math.pi * i / 12
        prim("cone", mat("sunray", "#FFD166", emit="#FFD166", emit_str=8.0), root, loc=(0.27 * math.cos(a), 0, 0.27 + 0.27 * math.sin(a)),
             rot=(0, -a + math.pi / 2, 0), radius1=0.04, radius2=0, depth=0.1, vertices=12)
    L = bpy.data.lights.new("sunlight", "POINT")
    L.energy, L.color = 80, (1.0, 0.75, 0.3)
    lo = bpy.data.objects.new("sunlight", L)
    bpy.context.collection.objects.link(lo)
    lo.location.z = 0.3
    link(lo, root)
    return ["#FFB703", "#FFD166", "#FB8500", "#FFE8A3"]


def it_car(root, on_hull=False):
    paint = mat("carpaint", "#D62828", rough=0.25, coat=1.0, metal=0.3)
    glass = mat("carglass", "#1B2733", rough=0.05, metal=0.6)
    tyre = mat("tyre", "#151515", rough=0.8)
    hub = mat("hub", "#C9CED6", rough=0.2, metal=1.0)
    lamp = mat("lamp", "#FFF3C4", emit="#FFF3C4", emit_str=6.0)
    z = 0.2 if on_hull else 0.1
    prim("cube", paint, root, loc=(0, 0, z + 0.06), scale=(0.34, 0.16, 0.06), bevel=0.035)
    prim("cube", glass, root, loc=(-0.03, 0, z + 0.16), scale=(0.17, 0.14, 0.055), bevel=0.04)
    prim("cube", paint, root, loc=(-0.03, 0, z + 0.205), scale=(0.15, 0.13, 0.012), bevel=0.01)
    wz = 0.17 if on_hull else 0.07  # on the boat the wheels sit on the hull sides (amphibious)
    wy = 0.2 if on_hull else 0.15
    for x in (-0.21, 0.21):
        for y in (-wy, wy):
            prim("cyl", tyre, root, loc=(x, y, wz), rot=(math.pi / 2, 0, 0), scale=(0.07, 0.07, 0.03), vertices=32, bevel=0.01)
            prim("cyl", hub, root, loc=(x, y + (0.031 if y > 0 else -0.031), wz), rot=(math.pi / 2, 0, 0), scale=(0.035, 0.035, 0.004), vertices=24)
    for y in (-0.1, 0.1):
        prim("sphere", lamp, root, loc=(0.34, y, z + 0.07), scale=(0.012, 0.03, 0.018), segments=12, ring_count=8)
    return ["#D62828", "#1B2733", "#151515", "#C9CED6"]


def it_egg(root):
    me = bpy.data.meshes.new("egg")
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=24, radius=0.17)
    for v in bm.verts:
        k = 1.08 if v.co.z < 0 else 0.9
        v.co.x *= k
        v.co.y *= k
        v.co.z *= 1.3
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("egg", me)
    bpy.context.collection.objects.link(ob)
    setmat(ob, mat("eggshell", "#F3E4CF", rough=0.35, noise_bump=0.08, noise_scale=200))
    smooth(ob)
    ob.location.z = 0.22
    link(ob, root)
    return ["#F3E4CF", "#FFFFFF", "#FFB200", "#F7D79A"]


# ====================================================================== results
def rs_pizzaboat(root):
    crust = mat("crust", "#D9A35B", rough=0.75, noise_bump=0.4, color2="#B87B3A", mix_scale=12)
    cheese = mat("cheese", "#F6C445", rough=0.35, sss=0.15, color2="#F2A33A", mix_scale=9)
    pep = mat("pepperoni", "#B3261E", rough=0.4, coat=0.4, noise_bump=0.2)
    hull(root, crust, cheese, L=0.5, Wd=0.22, D=0.18)
    for x in (-0.25, -0.08, 0.09, 0.25):  # pepperoni portholes
        prim("cyl", pep, root, loc=(x, -0.2 * (1 - 0.55 * max(0, x / 0.5) ** 2) + 0.01, 0.11), rot=(math.pi / 2, 0, 0), scale=(0.045, 0.045, 0.006), vertices=24)
        prim("cyl", pep, root, loc=(x, 0.2 * (1 - 0.55 * max(0, x / 0.5) ** 2) - 0.01, 0.11), rot=(math.pi / 2, 0, 0), scale=(0.045, 0.045, 0.006), vertices=24)
    prim("cyl", crust, root, loc=(0.0, 0, 0.42), scale=(0.018, 0.018, 0.25), vertices=16)  # breadstick mast
    sail = mesh_ob("slice", [(0.02, 0, 0.2), (0.02, 0, 0.66), (0.34, 0, 0.22)], [(0, 1, 2)], cheese, root, solid=0.012)
    for p in ((0.08, 0.3), (0.16, 0.24), (0.07, 0.48)):
        prim("cyl", pep, root, loc=(p[0], -0.012, p[1]), rot=(math.pi / 2, 0, 0), scale=(0.035, 0.035, 0.004), vertices=20)
    prim("cyl", crust, root, loc=(0.18, 0, 0.21), rot=(0, 1.5, 0), scale=(0.02, 0.02, 0.17), vertices=16)  # crust edge of the slice


def rs_sandcastle(root):
    s = mat("sandwet", "#D8B26A", rough=0.85, noise_bump=0.7, noise_scale=90, color2="#C29B55", mix_scale=25)
    prim("cube", s, root, loc=(0, 0, 0.09), scale=(0.3, 0.3, 0.09), bevel=0.01)
    for x in (-0.27, 0.27):
        for y in (-0.27, 0.27):
            prim("cyl", s, root, loc=(x, y, 0.2), scale=(0.08, 0.08, 0.2), vertices=32)
            for i in range(6):
                a = 2 * math.pi * i / 6
                prim("cube", s, root, loc=(x + 0.07 * math.cos(a), y + 0.07 * math.sin(a), 0.42), scale=(0.018, 0.018, 0.025))
    prim("cyl", s, root, loc=(0, 0, 0.32), scale=(0.13, 0.13, 0.15), vertices=40)
    prim("cone", s, root, loc=(0, 0, 0.56), radius1=0.15, radius2=0.0, depth=0.18, vertices=40)
    prim("cube", mat("door", "#6B3E26", rough=0.5), root, loc=(0, -0.301, 0.07), scale=(0.05, 0.004, 0.06))
    prim("cyl", mat("mast", "#6B4A2A", rough=0.6), root, loc=(0, 0, 0.72), scale=(0.006, 0.006, 0.08), vertices=8)
    mesh_ob("flag", [(0, 0, 0.8), (0, 0, 0.72), (0.1, 0, 0.76)], [(0, 1, 2)], mat("flag", "#E63946", rough=0.5), root, solid=0.004)


def rs_houseboat(root):
    hull(root, mat("hullblue", "#2F6FDB", rough=0.3, coat=0.6), mat("deckwood", "#A0703C", rough=0.6, noise_bump=0.3, noise_scale=80), L=0.5, Wd=0.24, D=0.17)
    h = empty("house", (0, 0, 0.17), root)
    it_house(h, 0.75)


def rs_vase(root):
    g = mat("glassvase", "#BFF6EE", rough=0.02, trans=1.0, ior=1.5)
    prof = [(0.0, 0.0), (0.16, 0.0), (0.2, 0.08), (0.24, 0.22), (0.2, 0.38), (0.1, 0.5), (0.085, 0.6), (0.11, 0.66), (0.1, 0.665),
            (0.075, 0.6), (0.085, 0.5), (0.185, 0.38), (0.225, 0.22), (0.185, 0.085), (0.15, 0.02), (0.0, 0.02)]
    lathe("vase", prof, g, root, seg=64)


def rs_diamond(root):
    d = mat("diamond", "#E8F7FF", rough=0.0, trans=1.0, ior=2.42)
    n = 16
    verts = [(0, 0, 0.05)]
    for i in range(n):
        a = 2 * math.pi * i / n
        verts.append((0.3 * math.cos(a), 0.3 * math.sin(a), 0.36))
    for i in range(n):
        a = 2 * math.pi * (i + 0.5) / n
        verts.append((0.2 * math.cos(a), 0.2 * math.sin(a), 0.47))
    faces = [(0, 1 + (i + 1) % n, 1 + i) for i in range(n)]
    for i in range(n):
        faces.append((1 + i, 1 + (i + 1) % n, 1 + n + i))
        faces.append((1 + (i + 1) % n, 1 + n + (i + 1) % n, 1 + n + i))
    faces.append(tuple(1 + n + i for i in range(n)))
    mesh_ob("gem", verts, faces, d, root, sm=False)
    for k in range(3):
        L = bpy.data.lights.new(f"gl{k}", "POINT")
        L.energy, L.color = 25, [(1, 0.85, 0.85), (0.8, 0.9, 1), (0.9, 1, 0.9)][k]
        lo = bpy.data.objects.new(f"gl{k}", L)
        bpy.context.collection.objects.link(lo)
        lo.location = (0.5 * math.cos(k * 2.1), 0.5 * math.sin(k * 2.1), 0.6)
        link(lo, root)


def rs_icecream(root):
    cone = mat("waffle", "#C98B3E", rough=0.7, noise_bump=0.8, noise_scale=25, color2="#A86B2A", mix_scale=18)
    c = prim("cone", cone, root, loc=(0, 0, 0.17), rot=(math.pi, 0, 0), radius1=0.13, radius2=0.01, depth=0.34, vertices=40)
    for z, col, r in ((0.38, "#F7A1C4", 0.135), (0.53, "#FFF4DC", 0.12), (0.66, "#9FE2BF", 0.1)):
        s = prim("sphere", mat(f"scoop{col}", col, rough=0.55, sss=0.3, noise_bump=0.25, noise_scale=30), root, loc=(0, 0, z), scale=(r, r, r * 0.9), segments=32, ring_count=16)
        displace(s, 0.012, 0.08, 0)
    prim("sphere", mat("cherry", "#C1121F", rough=0.1, coat=1.0), root, loc=(0, 0, 0.77), scale=(0.035, 0.035, 0.035), segments=20, ring_count=12)


def rs_snowflake(root):
    m = mat("snowice", "#E6F7FF", rough=0.1, trans=0.6, ior=1.31, emit="#CFEFFF", emit_str=1.2)
    h = empty("flake", (0, 0, 0.4), root)
    h.rotation_euler.x = math.pi / 2
    prim("cyl", m, h, scale=(0.06, 0.06, 0.012), vertices=6, sm=False)
    for i in range(6):
        a = 2 * math.pi * i / 6
        arm = empty(f"arm{i}", (0, 0, 0), h)
        arm.rotation_euler.z = a
        prim("cube", m, arm, loc=(0.2, 0, 0), scale=(0.2, 0.014, 0.01), sm=False)
        for d, Lb in ((0.13, 0.07), (0.25, 0.05)):
            for s in (1, -1):
                b = prim("cube", m, arm, loc=(d + Lb * 0.5, s * Lb * 0.6, 0), rot=(0, 0, s * 0.9), scale=(Lb, 0.01, 0.008), sm=False)
        prim("ico", m, arm, loc=(0.4, 0, 0), subdivisions=1, radius=0.02)


def rs_raisins(root):
    m = mat("raisin", "#4A2416", rough=0.3, coat=0.6, noise_bump=0.9, noise_scale=20, color2="#2E140C", mix_scale=8)
    plate = prim("cyl", mat("plate", "#F2F2F2", rough=0.2, coat=0.5), root, loc=(0, 0, 0.015), scale=(0.38, 0.38, 0.015), vertices=64, bevel=0.01)
    r2 = random.Random(3)
    for i in range(18):
        a, rr = r2.uniform(0, 6.28), 0.28 * math.sqrt(r2.random())
        s = prim("sphere", m, root, loc=(rr * math.cos(a), rr * math.sin(a), 0.06 + 0.04 * (i % 3)), rot=(r2.random(), r2.random(), r2.random()), scale=(0.06, 0.045, 0.035), segments=20, ring_count=12)
        displace(s, 0.012, 0.03, 0)


def rs_boatcar(root):
    hull(root, mat("hullwhite", "#F4F1EA", rough=0.3, coat=0.5), mat("deckwood", "#A0703C", rough=0.6, noise_bump=0.3, noise_scale=80), L=0.48, Wd=0.21, D=0.16)
    c = empty("car", (0, 0, 0.0), root)
    it_car(c, on_hull=True)
    prop = empty("prop", (-0.5, 0, 0.08), root)
    for i in range(3):
        b = prim("cube", mat("hub", "#C9CED6", rough=0.2, metal=1.0), prop, rot=(i * 2.09, 0, 0), scale=(0.006, 0.012, 0.06))
    for f in range(1, FRAMES + 1, 10):
        prop.rotation_euler.x = f * 0.6
        prop.keyframe_insert("rotation_euler", frame=f)


def rs_friedegg(root):
    white = mat("eggwhite", "#FBFBF6", rough=0.25, sss=0.3, coat=0.3)
    yolk = mat("yolk", "#FFB000", rough=0.15, coat=1.0, sss=0.4)
    n = 48
    verts = [(0, 0, 0.0)] + [((0.36 + 0.05 * math.sin(3 * a) + 0.03 * math.sin(7 * a + 1)) * math.cos(a), (0.34 + 0.05 * math.cos(5 * a)) * math.sin(a), 0.0)
                            for a in [2 * math.pi * i / n for i in range(n)]]
    faces = [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)]
    ob = mesh_ob("white", verts, faces, white, root, sm=True, solid=0.035)
    ob.location.z = 0.04
    subsurf(ob, 2)
    prim("sphere", yolk, root, loc=(0.03, 0.02, 0.06), scale=(0.13, 0.13, 0.07), segments=40, ring_count=20)
    pan = mat("pan", "#202124", rough=0.35, metal=0.8)
    prim("cyl", pan, root, loc=(0, 0, 0.012), scale=(0.44, 0.44, 0.012), vertices=64, bevel=0.008)


ITEMS = {"pizza": it_pizza, "boat": it_boat, "water": it_water, "sand": it_sand, "house": it_house, "fire": it_fire, "coal": it_coal,
         "anvil": it_anvil, "milk": it_milk, "ice": it_ice, "cloud": it_cloud, "grapes": it_grapes, "sun": it_sun, "car": it_car, "egg": it_egg}
RESULTS = {"pizzaboat": rs_pizzaboat, "sandcastle": rs_sandcastle, "houseboat": rs_houseboat, "vase": rs_vase, "diamond": rs_diamond,
           "icecream": rs_icecream, "snowflake": rs_snowflake, "raisins": rs_raisins, "boatcar": rs_boatcar, "friedegg": rs_friedegg}


# ====================================================================== the set
def build_set(c):
    sc = bpy.context.scene
    # counter + backdrop
    counter = mat("counter", "#2A2D34", rough=0.25, coat=0.6, color2="#3A3E47", mix_scale=2.5, noise_bump=0.05)
    prim("cube", counter, None, loc=(0, 0.5, -0.05), scale=(6, 4, 0.05), sm=False)
    wallm = mat("backwall", c.get("wall", "#14161C"), rough=0.9)
    prim("cube", wallm, None, loc=(0, 4.2, 3), scale=(8, 0.1, 4), sm=False)
    # motor base
    body = mat("basebody", "#18191D", rough=0.3, metal=0.6, coat=0.8)
    chrome = mat("chrome", "#E6E9EE", rough=0.08, metal=1.0)
    glow = mat("button", c["accent"], emit=c["accent"], emit_str=6.0)
    base = prim("cyl", body, None, loc=(0, 0, BASE_Z / 2), scale=(0.62, 0.62, BASE_Z / 2), vertices=64, bevel=0.05)
    prim("torus", chrome, None, loc=(0, 0, BASE_Z - 0.02), major_radius=0.6, minor_radius=0.025, major_segments=64, minor_segments=12)
    prim("cube", mat("panel", "#0E0F12", rough=0.15, coat=1.0), None, loc=(0, -0.6, 0.45), scale=(0.3, 0.04, 0.16), bevel=0.03)
    for i, x in enumerate((-0.17, 0, 0.17)):
        prim("cyl", glow if i == 1 else chrome, None, loc=(x, -0.645, 0.45), rot=(math.pi / 2, 0, 0), scale=(0.05, 0.05, 0.02), vertices=32)
    # jar group (lifts at the reveal)
    jar = empty("jar", (0, 0, BASE_Z))
    glass = mat("jarglass", "#F5FBFF", rough=0.02, trans=1.0, ior=1.45)
    prof = [(0.44, 0.04), (0.47, 0.3), (0.52, 0.9), (0.56, JAR_H), (0.53, JAR_H), (0.49, 0.9), (0.44, 0.3), (0.41, 0.06), (0.0, 0.06)]
    lathe("jarshell", [(0.0, 0.0), (0.42, 0.0)] + prof, glass, jar, seg=64)
    prim("cyl", mat("jarcollar", "#1B1C20", rough=0.4), jar, loc=(0, 0, 0.03), scale=(0.5, 0.5, 0.06), vertices=64, bevel=0.02)
    lid = empty("lid", (0, 0, JAR_H + 3.5), jar)
    prim("cyl", mat("lidrubber", "#111214", rough=0.6), lid, loc=(0, 0, 0.04), scale=(0.585, 0.585, 0.045), vertices=64, bevel=0.02)
    prim("cyl", chrome, lid, loc=(0, 0, 0.1), scale=(0.12, 0.12, 0.03), vertices=32, bevel=0.01)
    blades = empty("blades", (0, 0, 0.16), jar)
    for i in range(4):
        b = prim("cube", chrome, blades, rot=(0.35 * (1 if i % 2 else -1), 0, i * math.pi / 2), scale=(0.2, 0.025, 0.004), bevel=0.003)
        b.location = (0.1 * math.cos(i * math.pi / 2), 0.1 * math.sin(i * math.pi / 2), 0)
    prim("cyl", chrome, blades, scale=(0.035, 0.035, 0.03), vertices=24)
    return jar, lid, blades


def lights(c):
    sc = bpy.context.scene
    world = bpy.data.worlds.new("w")
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs["Color"].default_value = hexc(c.get("sky", "#1A1F2B"))
    bg.inputs["Strength"].default_value = 1.2

    def area(name, loc, energy, color, size, target=(0, 0, 1.3)):
        L = bpy.data.lights.new(name, "AREA")
        L.energy, L.color, L.size = energy, color, size
        o = bpy.data.objects.new(name, L)
        bpy.context.collection.objects.link(o)
        o.location = loc
        d = Vector(target) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        return o
    area("key", (-2.6, -3.0, 3.6), 1600, (1.0, 0.93, 0.85), 2.5)
    area("fill", (3.0, -2.6, 1.8), 700, (0.8, 0.88, 1.0), 3.0)
    rim_col = tuple(hexc(c["accent"])[:3])
    area("rim", (1.6, 2.6, 3.2), 1200, rim_col, 1.5)
    area("rim2", (-1.8, 2.4, 2.4), 700, (0.6, 0.75, 1.0), 1.5)
    area("top", (0, -0.4, 5.5), 600, (1, 1, 1), 3.0, (0, 0, 0))
    # a coloured pool of light on the back wall behind the blender
    w = area("wallwash", (0, 1.0, 1.2), 1500, rim_col, 4.0, (0, 4.2, 2.6))
    w.data.shape = "DISK"


def camera():
    sc = bpy.context.scene
    cd = bpy.data.cameras.new("cam")
    cam = bpy.data.objects.new("cam", cd)
    bpy.context.collection.objects.link(cam)
    sc.camera = cam
    cd.lens = 42
    cd.dof.use_dof = True
    cd.dof.aperture_fstop = 3.2
    tgt = empty("camtarget", (0, 0, 1.45))
    tr = cam.constraints.new("TRACK_TO")
    tr.target, tr.track_axis, tr.up_axis = tgt, "TRACK_NEGATIVE_Z", "UP_Y"
    cd.dof.focus_object = tgt
    for f, loc, t in ((1, (0.35, -6.4, 2.5), (0, 0, 1.55)), (T["blend"], (0.1, -5.6, 2.35), (0, 0, 1.6)), (T["flash"], (0.0, -5.3, 2.3), (0, 0, 1.6)),
                      (T["pop_end"] + 10, (0.0, -4.0, 1.85), (0, 0, 1.28)), (FRAMES, (-0.35, -3.75, 1.8), (0, 0, 1.26))):
        cam.location = loc
        cam.keyframe_insert("location", frame=f)
        tgt.location = t
        tgt.keyframe_insert("location", frame=f)
    return cam


def drop(root, f0, f1, z_land, spin):
    """Fall from above the frame, land with a squash, settle."""
    for f, z, s, r in ((1, 6.0, (1, 1, 1), 0), (f0, 4.2, (1, 1, 1), 0), (f1, z_land, (1.12, 1.12, 0.82), spin), (f1 + 4, z_land + 0.08, (0.95, 0.95, 1.08), spin * 1.05),
                       (f1 + 9, z_land, (1, 1, 1), spin * 1.08)):
        root.location = (0, 0, z)
        root.keyframe_insert("location", frame=f)
        root.scale = s
        root.keyframe_insert("scale", frame=f)
        root.rotation_euler = (0, 0, r)
        root.keyframe_insert("rotation_euler", frame=f)


def blend_fx(c, jar, blades, items):
    pal = c["palette"]
    b0, fl = T["blend"], T["flash"]
    # blades: angle accumulates with a spin-up
    ang, w = 0.0, 0.0
    for f in range(b0 - 2, FRAMES + 1, 2):
        if f < fl:
            w = min(2.2, w + 0.06)
        else:
            w = max(0.0, w - 0.2)
        ang += w
        blades.rotation_euler.z = ang
        blades.keyframe_insert("rotation_euler", frame=f)
    # items wobble, tumble and shrink into the vortex
    for k, it in enumerate(items):
        it.keyframe_insert("scale", frame=b0 + 10)
        it.keyframe_insert("location", frame=b0 + 10)
        for i, f in enumerate(range(b0 + 14, fl - 30, 6)):
            q = (f - b0) / (fl - 30 - b0)
            s = max(0.0, 1 - q ** 1.4)
            it.scale = (s, s, s)
            it.location = (0.12 * math.sin(f * 0.5 + k * 3), 0.12 * math.cos(f * 0.45 + k), BASE_Z + 0.25 + 0.35 * q + 0.1 * math.sin(f * 0.8 + k))
            it.rotation_euler = (math.sin(f * 0.3 + k) * 2 * q, math.cos(f * 0.27) * 2 * q, f * 0.25 * (1 if k else -1))
            for path in ("scale", "location", "rotation_euler"):
                it.keyframe_insert(path, frame=f)
        it.scale = (0, 0, 0)
        it.keyframe_insert("scale", frame=fl - 28)
    # smoothie: a swirled liquid that rises, coloured by both items
    liq = mat("smoothie", pal[0], rough=0.18, coat=0.5, sss=0.2, color2=pal[4] if len(pal) > 4 else pal[-1], mix_scale=3.5)
    lq = prim("cyl", liq, jar, loc=(0, 0, 0.1), scale=(0.44, 0.44, 0.001), vertices=64)
    lq.modifiers.new("tw", "SIMPLE_DEFORM").deform_method = "TWIST"
    for f, h in ((b0 + 20, 0.001), (b0 + 60, 0.25), (fl - 25, 0.62), (fl - 2, 0.66), (fl, 0.0)):
        lq.scale = (0.43, 0.43, h)
        lq.location.z = 0.08 + h
        lq.keyframe_insert("scale", frame=f)
        lq.keyframe_insert("location", frame=f)
    for f in range(b0, fl + 1, 6):
        lq.rotation_euler.z = (f - b0) * 0.35
        lq.keyframe_insert("rotation_euler", frame=f)
    # vortex bits: rings of chunks orbiting on spinning empties
    mats = [mat(f"bit{i}", col, rough=0.35, coat=0.4) for i, col in enumerate(pal)]
    for ring in range(7):
        e = empty(f"vortex{ring}", (0, 0, 0.3 + ring * 0.15), jar)
        n = 14
        for i in range(n):
            a = 2 * math.pi * i / n + ring
            r = 0.16 + 0.22 * ((i * 7 + ring) % 5) / 5
            ob = prim("ico", mats[(i + ring) % len(mats)], e, loc=(r * math.cos(a), r * math.sin(a), 0.05 * math.sin(i)), subdivisions=1, radius=0.035 + 0.02 * ((i + ring) % 3) / 2, sm=False)
            ob.rotation_euler = (i, ring, i * ring)
        e.scale = (0, 0, 0)
        e.keyframe_insert("scale", frame=b0 + 12)
        for f in range(b0 + 20, fl + 1, 4):
            q = (f - b0) / (fl - b0)
            s = min(1.0, (f - b0 - 12) / 30) * (1 - 0.35 * q)
            e.scale = (s, s, s * (1 + 0.6 * q))
            e.rotation_euler.z = (f - b0) * (0.22 + 0.04 * ring) * (1 + 1.8 * q)
            e.location.z = 0.3 + ring * 0.15 + 0.06 * math.sin(f * 0.4 + ring)
            for path in ("scale", "rotation_euler", "location"):
                e.keyframe_insert(path, frame=f)
        e.scale = (0, 0, 0)
        e.keyframe_insert("scale", frame=fl + 1)
    # jar shakes while blending
    for f in range(b0 + 6, fl, 2):
        q = (f - b0) / (fl - b0)
        jar.location = (0.008 * q * math.sin(f * 7.3), 0.008 * q * math.cos(f * 5.1), BASE_Z)
        jar.keyframe_insert("location", frame=f)
    # flash core
    core = prim("sphere", mat("flashcore", "#FFFFFF", emit=c["accent"], emit_str=60.0), jar, loc=(0, 0, 0.7), scale=(0, 0, 0), segments=24, ring_count=12)
    for f, s in ((fl - 6, 0.0), (fl, 0.5), (fl + 4, 0.9), (fl + 9, 0.0)):
        core.scale = (s, s, s)
        core.keyframe_insert("scale", frame=f)


def reveal(c, jar, lid, res):
    fl = T["flash"]
    for f, z in ((T["lift"], BASE_Z), (T["lift"] + 22, BASE_Z + 4.6)):
        jar.location = (0, 0, z)
        jar.keyframe_insert("location", frame=f)
    res.location = (0, 0, BASE_Z + 0.02)
    K = 1.45  # the result is the hero: bigger than the inputs
    for f, s, r in ((1, 0.0, 0.0), (T["pop"], 0.0, -1.2), (T["pop"] + 12, 1.18 * K, -0.2), (T["pop_end"], 0.96 * K, 0.25), (T["pop_end"] + 8, K, 0.4)):
        res.scale = (s, s, s)
        res.keyframe_insert("scale", frame=f)
        res.rotation_euler.z = r
        res.keyframe_insert("rotation_euler", frame=f)
    for f in range(T["pop_end"] + 12, FRAMES + 1, 6):
        res.rotation_euler.z = 0.4 + (f - T["pop_end"] - 8) * 0.03
        res.keyframe_insert("rotation_euler", frame=f)
    # sparkle burst
    sp = mat("spark", "#FFFFFF", emit=c["accent"], emit_str=25.0)
    r2 = random.Random(11)
    for i in range(36):
        a, el = r2.uniform(0, 6.28), r2.uniform(-0.3, 1.2)
        d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
        ob = prim("ico", sp, None, loc=(0, 0, BASE_Z + 0.35), subdivisions=1, radius=0.025, sm=False)
        for f, k, s in ((1, 0, 0), (T["pop"] - 1, 0, 0), (T["pop"], 0.1, 1), (T["pop"] + 22, 1.0, 0.5), (T["pop"] + 34, 1.15, 0)):
            ob.location = Vector((0, 0, BASE_Z + 0.35)) + d * (1.3 * k)
            ob.scale = (s, s, s)
            ob.keyframe_insert("location", frame=f)
            ob.keyframe_insert("scale", frame=f)


def lid_anim(lid):
    for f, z in ((1, JAR_H + 3.5), (T["lid"], JAR_H + 1.2), (T["lid_on"], JAR_H - 0.01), (T["lid_on"] + 3, JAR_H + 0.02), (T["lid_on"] + 6, JAR_H)):
        lid.location = (0, 0, z)
        lid.keyframe_insert("location", frame=f)


def render_setup(out, first, last):
    sc = bpy.context.scene
    sc.render.engine = "BLENDER_EEVEE_NEXT"
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
    sc.render.fps = FPS
    sc.frame_start, sc.frame_end = first, last
    ee = sc.eevee
    for attr, val in (("taa_render_samples", 32), ("use_raytracing", True), ("use_shadows", True), ("shadow_ray_count", 2), ("use_gtao", True)):
        try:
            setattr(ee, attr, val)
        except Exception:  # noqa: BLE001
            pass
    try:
        ee.ray_tracing_options.resolution_scale = "2"
    except Exception:  # noqa: BLE001
        pass
    sc.render.use_motion_blur = True
    try:
        sc.render.motion_blur_shutter = 0.4
    except Exception:  # noqa: BLE001
        pass
    vs = sc.view_settings
    try:
        vs.view_transform = "AgX"
        vs.look = "AgX - Punchy"
    except Exception:  # noqa: BLE001
        try:
            vs.look = "Punchy"
        except Exception:  # noqa: BLE001
            pass
    # bloom via compositor glare
    sc.use_nodes = True
    nt = sc.node_tree
    rl = nt.nodes["Render Layers"]
    comp = nt.nodes["Composite"]
    g = nt.nodes.new("CompositorNodeGlare")
    for attr, val in (("glare_type", "BLOOM"), ("quality", "HIGH"), ("threshold", 1.0), ("size", 7), ("mix", -0.75)):
        try:
            setattr(g, attr, val)
        except Exception:  # noqa: BLE001
            pass
    nt.links.new(rl.outputs["Image"], g.inputs["Image"])
    nt.links.new(g.outputs["Image"], comp.inputs["Image"])
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGB"
    sc.render.image_settings.compression = 15
    sc.render.filepath = str(Path(out) / "f")


def lights_under(root):
    out = []
    for ob in bpy.data.objects:
        p = ob.parent
        while p is not None and p != root:
            p = p.parent
        if ob.type == "LIGHT" and p == root:
            out.append(ob)
    return out


def light_window(root, on, off):
    """Point lights ignore their parent's scale, so switch them with the object they belong to."""
    for lo in lights_under(root):
        e = lo.data.energy
        for f, v in ((1, 0.0 if on > 1 else e), (on, e), (off, e), (off + 1, 0.0)):
            lo.data.energy = v
            lo.data.keyframe_insert("energy", frame=f)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    cid, out = argv[0], argv[1]
    stills = [int(x) for x in argv[3:]] if len(argv) > 2 and argv[2] == "stills" else None
    first, last = (int(argv[2]), int(argv[3])) if len(argv) > 3 and not stills else (1, FRAMES)
    c = COMBOS[cid]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    lights(c)
    camera()
    jar, lid, blades = build_set(c)
    items = []
    for k, name in enumerate((c["a"], c["b"])):
        root = empty(f"item{k}", (0, 0, 6))
        ITEMS[name](root)
        drop(root, T["a" if k == 0 else "b"], T["a_land" if k == 0 else "b_land"], BASE_Z + 0.08 + 0.3 * k, 0.5 if k else -0.4)
        light_window(root, T["a" if k == 0 else "b"], T["flash"] - 30)
        items.append(root)
    lid_anim(lid)
    blend_fx(c, jar, blades, items)
    res = empty("result", (0, 0, BASE_Z))
    RESULTS[c["result"]](res)
    light_window(res, T["pop"] + 4, FRAMES + 5)
    reveal(c, jar, lid, res)
    render_setup(out, first, last)
    if stills:
        sc = bpy.context.scene
        for f in stills:
            sc.frame_set(f)
            sc.render.filepath = str(Path(out) / f"still_{f:04d}.png")
            bpy.ops.render.render(write_still=True)
    else:
        bpy.ops.render.render(animation=True)


if __name__ == "__main__":
    main()
