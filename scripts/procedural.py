"""Procedural geometry and lighting for the bundled presets. Requires Blender."""
import math
from mathutils import Vector
import random
import bpy


def material(name, color, roughness=.68, emission=0):
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*color, 1)
    m.use_nodes = True
    p = m.node_tree.nodes.get("Principled BSDF")
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = roughness
    if emission:
        p.inputs["Emission Color"].default_value = (*color, 1)
        p.inputs["Emission Strength"].default_value = emission
    return m


def mesh(scene, name, v, faces, mat):
    d = bpy.data.meshes.new(name)
    d.from_pydata(v, [], faces)
    d.update()
    ob = bpy.data.objects.new(name, d)
    scene.collection.objects.link(ob)
    if mat is not None:
        ob.data.materials.append(mat)
    return ob


def cube(scene, name, loc, size, mat):
    a, b, c = (x * .5 for x in size)
    v = [(-a,-b,-c), (a,-b,-c), (a,b,-c), (-a,b,-c),
         (-a,-b,c), (a,-b,c), (a,b,c), (-a,b,c)]
    ob = mesh(scene, name, v, [(3,2,1,0),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)], mat)
    ob.location = loc
    return ob


def tapered(scene, name, a, b, r1, r2, mat, sides=8):
    a, b = Vector(a), Vector(b)
    z = (b-a).normalized()
    other = Vector((0,1,0) if abs(z.y) < .94 else (1,0,0))
    x = z.cross(other).normalized()
    y = z.cross(x)
    v = [base+radius*(math.cos(i*math.tau/sides)*x+math.sin(i*math.tau/sides)*y)
         for base, radius in ((a,r1),(b,r2)) for i in range(sides)]
    f = [tuple(range(sides-1,-1,-1)),tuple(range(sides,2*sides))]
    f += [(i,(i+1)%sides,(i+1)%sides+sides,i+sides) for i in range(sides)]
    return mesh(scene,name,v,f,mat)


def lighting(scene, color):
    world = bpy.data.worlds.new(f"{scene.name} · atmosphere")
    scene.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes.get("Background")
    bg.inputs[0].default_value = (*color, 1)
    bg.inputs[1].default_value = .8
    sun = bpy.data.lights.new("Broad winter sunlight", "SUN")
    sun.energy = 2.5
    sun.angle = .25
    sun.color = (.79, .87, 1)
    ob = bpy.data.objects.new(sun.name, sun)
    scene.collection.objects.link(ob)
    ob.rotation_euler = (.55, -.48, -.54)
    d = bpy.data.lights.new("Soft reflected light", "AREA")
    d.energy = 420
    d.shape = 'DISK'
    d.size = 10
    ob = bpy.data.objects.new(d.name, d)
    scene.collection.objects.link(ob)
    ob.location = (3,-5,9)
    ob.rotation_euler = (Vector((0,2,0))-ob.location).to_track_quat('-Z','Y').to_euler()


def ridge(scene, rng, y, depth, height, count, tint):
    mats = [material(f"Ridge {tint}/{i}", c) for i,c in enumerate(tint)]
    v = []
    n = count + 1
    rr = 5
    for j in range(rr):
        for i in range(n):
            x = 4.2*(i-count*.5)
            peak = .5+.29*math.sin(i*.94+.78*y)+.22*math.cos(i*1.34-y)
            lift = math.sin(math.pi*j/(rr-1))**.65
            v.append((x+rng.uniform(-1,1), y+depth*j/(rr-1)+rng.uniform(-.46,.46),
                      max(-.11,.03 + height*lift*peak+rng.uniform(-.38,.62))))
    f = []
    for j in range(rr-1):
        for i in range(count):
            a = j*n+i
            f.extend(((a,a+1,a+n),(a+1,a+n+1,a+n)))
    ob = mesh(scene, 'Faceted layered ridgeline',v,f,mats[0])
    for m in mats[1:]:
        ob.data.materials.append(m)
    for idx,p in enumerate(ob.data.polygons):
        high = sum(v[i][2] for i in f[idx])/3
        p.material_index = 2 if high > height*.47 else (1 if rng.random()<.29 else 0)


def weather(scene, start, end, rain=False):
    rng = random.Random(720)
    mat = material("Snow grains" if not rain else "Rain threads",
                   (.80,.88,1) if not rain else (.48,.64,.81), emission=.45)
    for layer in range(3):
        vv, ff = [], []
        for i in range(120 if not rain else 150):
            x,y,z = rng.uniform(-25,25),rng.uniform(-15,35),rng.uniform(.1,12)
            scale = rng.uniform(.018,.074) * (1.0+.21*layer)
            a=len(vv)
            if rain:
                vv.extend([(x,y,z),(x+.012,y,z),(x+.06,y,z+.34)])
            else:
                vv.extend([(x-scale,y,z),(x,y+.01,z+scale),(x+scale,y,z),(x,y-.01,z-scale)])
            ff.append(tuple(range(a,len(vv))))
        flake = mesh(scene, 'Drifting snow' if not rain else 'Wind-driven rain', vv, ff, mat)
        flake.location = (0,0,1.1)
        flake.keyframe_insert(data_path="location", frame=start)
        seconds = (end-start+1) / scene.render.fps
        flake.location = ((.21 + .13*layer)*seconds,0,1.1-seconds*(2.4 if rain else .31+.11*layer))
        flake.keyframe_insert(data_path="location", frame=end)


def frozen_boat(scene, start, end):
    wood = material("Blackened wood",(.041,.029,.025),.64)
    trim = material("Faded cedar",(.20,.104,.045))
    woven = material("Rush cape",(.22,.15,.083))
    ink = material("Ink sleeves",(.024,.033,.043))
    skin = material("Warm skin",(.36,.214,.12))
    x,y,z = (0,3,.30)
    root = bpy.data.objects.new("Fisherman and sampan",None)
    scene.collection.objects.link(root)
    root.location = (x,y,z)
    def boat(name,v,f,m):
        ob = mesh(scene,name,v,f,m); ob.parent=root
        return ob
    boat("Carved hull",
         [(-1.65,0,.16),(-1,-.46,.12),(.8,-.41,.11),(1.6,0,.22),(.81,.41,.11),(-.98,.45,.12),
          (-1,0,-.18),(-.61,-.24,-.20),(.52,-.23,-.20),(1.04,0,-.16),(.52,.24,-.20),(-.61,.24,-.20)],
         [(6,7,1,0),(7,8,2,1),(8,9,3,2),(9,10,4,3),(10,11,5,4),(11,6,0,5),
          (11,10,9,8,7,6),(0,1,2,3,4,5)],wood)
    def t(name,a,b,r1,r2,m,sides=8):
        ob=tapered(scene,name,a,b,r1,r2,m,sides); ob.parent=root
        return ob
    for a,b in [((-1.64,0,.17),(-1,-.46,.13)),((-1,-.46,.13),(.80,-.41,.12)),((.80,-.41,.12),(1.59,0,.23)),
                ((-1.64,0,.17),(-.98,.45,.13)),((-.98,.45,.13),(.81,.41,.12)),((.81,.41,.12),(1.59,0,.23))]:
        t("Cedar gunwale",a,b,.025,.025,trim)
    t("Rain cape",(-.27,0,.12),(-.29,0,.65),.28,.142,woven,12)
    t("Head",(-.30,-.01,.64),(-.28,-.01,.83),.105,.113,skin)
    t("Bamboo hat",(-.27,-.025,.79),(-.36,.01,.94),.33,.028,woven,14)
    t("Bent arm",(-.22,-.025,.54),(.17,-.12,.35),.092,.047,ink)
    t("Hand",(.17,-.12,.35),(.26,-.15,.38),.047,.037,skin)
    t("Fishing rod",(.20,-.13,.38),(1.96,-.27,.96),.02,.008,trim)
    t("Fishing line",(1.96,-.27,.96),(2.18,-.32,-.27),.003,.002,ink)
    root.keyframe_insert(data_path="location",frame=start)
    root.keyframe_insert(data_path="rotation_euler",frame=start)
    mid=(start+end)//2
    if mid>start:
        root.location = (x+.03,y+.05,z+.022)
        root.rotation_euler = (.025,.012,0)
        root.keyframe_insert(data_path="location",frame=mid)
        root.keyframe_insert(data_path="rotation_euler",frame=mid)
    root.location = (x+.12,y-.05,z)
    root.rotation_euler = (-.015,-.005,-.009)
    root.keyframe_insert(data_path="location",frame=end)
    root.keyframe_insert(data_path="rotation_euler",frame=end)


def pine(scene,x,y,h,matched):
    trunk, need, ice=matched
    tapered(scene,"Pine trunk",(x,y,0),(x,y,h*.88),h*.045,h*.015,trunk,7)
    for k in range(4):
        a=h*(.19+.16*k)
        r=h*(.30-.053*k)
        tapered(scene,"Pine branches",(x,y,a),(x-.10,y,a+h*.315),r,.011,need,7)
        tapered(scene,"Fresh snow on branches",(x-.01,y,a+h*.09),(x-.10,y,a+h*.34),r*.78,.007,ice,7)


def river(scene,start,end,forest=False):
    rng=random.Random(594 if forest else 771)
    lighting(scene,(.24,.35,.51))
    snow=material("Snow field",(.66,.76,.89),.89)
    ice=material("Snow top",(.86,.92,1),.87)
    water=material("Frozen river surface",(.067,.156,.239),.27)
    dirt=material("Bark",(.10,.09,.094))
    needles=material("Pine needles",(.052,.106,.129))
    ridge(scene,rng,21,14,8,16,((.23,.33,.43),(.37,.49,.56),(.56,.66,.74)))
    ridge(scene,rng,39,16,13,16,((.39,.49,.62),(.45,.56,.66),(.59,.69,.77)))
    ridge(scene,rng,60,20,19,18,((.49,.59,.72),(.52,.62,.73),(.67,.74,.83)))
    if forest:
        cube(scene,"Snow ground",(0,7,-.16),(90,72,.25),snow)
        for side in (-1,1):
            for i in range(24):
                x=side*rng.uniform(2.2,16); y=rng.uniform(-3,28)
                pine(scene,x,y,rng.uniform(1.4,4.5),(dirt,needles,ice))
        for i in range(18):
            y=-8+1.4*i
            cube(scene,"Buried path",(.4*math.sin(y*.28),y,-.032),(2.6,1.42,.022),
                 material("Packed pale path",(.53,.63,.77)))
    else:
        cube(scene,"River",(0,0,-.13),(83,65,.22),water)
        for side in (-1,1):
            v=[]
            for i in range(17):
                y=-20+i*3.6
                x=side*(5.3+1.9*math.sin(i*.73+side*.9))
                v.extend([(x,y,.035),(side*31,y,rng.uniform(.12,.58))])
                if i>1 and rng.random()>.23:
                    pine(scene,x+side*rng.uniform(.7,6),y,rng.uniform(1.1,3.5),(dirt,needles,ice))
            faces=[(i,i+1,i+3,i+2) if side==1 else (i+2,i+3,i+1,i) for i in range(0,len(v)-2,2)]
            mesh(scene,"Snow-covered banks",v,faces,snow)
        lines=material("Wind marks on water",(.131,.265,.375),.76)
        for i in range(33):
            x, y=rng.uniform(-4.25,4.25), rng.uniform(-15,25)
            d=rng.uniform(.12,.91)
            mesh(scene, "Surface ripples", [(x-d,y,.004),(x,y+.075,.004),
                 (x+d,y+.11,.004),(x,y+.032,.004)], [(0,1,2,3)], lines)
        frozen_boat(scene,start,end)
    weather(scene,start,end)


def hut(scene,start,end):
    rng=random.Random(555)
    lighting(scene,(.12,.19,.26))
    earth=material("Wet clay",(.11,.085,.064))
    clay=material("Plaster",(.28,.16,.09))
    straw=material("Wet thatch",(.28,.211,.093))
    beam=material("Ceiling timbers",(.105,.055,.025))
    glow=material("Window glow",(1,.38,.10),emission=3)
    cube(scene,"Wet field",(0,0,-.16),(70,46,.3),earth)
    cube(scene,"Front wall",(0,3,1.05),(4.4,.24,2.14),clay)
    for x in (-2.17,2.17):
        cube(scene,"Side wall",(x,4.3,1.04),(.22,2.7,2.12),clay)
    cube(scene,"Lit window",(.96,2.86,1.29),(.79,.10,.88),glow)
    cube(scene,"Wooden door",(-.70,2.86,.85),(.79,.11,1.68),beam)
    for side in (-1,1):
        for i in range(18):
            x=-2.55+i*.30
            y=4.20+side*.78
            ob=cube(scene,"Layered thatch",(x,y,2.81),(.39,2.03,.19),straw)
            ob.rotation_euler.x=-side*.53
            if (i + side) % 6 == 0:
                ob.keyframe_insert(data_path="location",frame=start)
                ob.keyframe_insert(data_path="rotation_euler",frame=start)
                # A visible action built from animated 3D geometry, not a zoom on a still.
                ob.location.x+=rng.uniform(1.9,4.2); ob.location.y-=rng.uniform(.4,1.0)
                ob.location.z+=rng.uniform(.57,1.4)
                ob.rotation_euler.y+=rng.uniform(.5,1.3)
                ob.keyframe_insert(data_path="location",frame=end)
                ob.keyframe_insert(data_path="rotation_euler",frame=end)
    weather(scene,start,end,rain=True)


def build_shot(scene, shot, start, end):
    preset = shot["preset"]
    if preset == "snow-river":
        river(scene,start,end)
    elif preset == "snow-forest":
        river(scene,start,end,forest=True)
    elif preset == "hut-storm":
        hut(scene,start,end)
    else:
        raise ValueError(f"no scene builder accepted {preset!r}")
