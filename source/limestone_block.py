"""Builds the Limestone block node group: a slab of quarried, layered limestone, split by hand. Imported by build.py."""
import bpy, math
from mathutils import Vector

def group(name):
    g = bpy.data.node_groups.new(name, 'GeometryNodeTree'); g.is_modifier = True; I = g.interface
    I.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry'); I.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    def S(p, n, t, d=None, lo=None, hi=None, sub=None, tip=''):
        s = I.new_socket(n, in_out='INPUT', socket_type='NodeSocket' + t, parent=p); s.description = tip
        if sub: s.subtype = sub
        if d is not None: s.default_value = d
        if lo is not None: s.min_value = lo
        if hi is not None: s.max_value = hi
        return s
    return g, I, S


class Nodes:
    """Short names for adding maths and geometry nodes."""
    def __init__(self, g): self.g, self.n, self.gi, self.made = g, 0, None, {}; self.gi = self.N('NodeGroupInput').outputs
    def N(self, t, **k):
        n = self.g.nodes.new(t); self.n += 1; n.name = f'{self.n}'; n.location = ((self.n % 40) * 190, -(self.n // 40) * 320)
        for a, b in k.items(): setattr(n, a, b)
        return n
    def L(self, a, b): self.g.links.new(a, b)
    def put(self, v, s):
        if isinstance(v, (int, float, tuple)): s.default_value = int(v) if s.type == 'INT' else v
        else: self.L(v, s)
    def m(self, op, *a):
        if all(isinstance(v, (int, float)) for v in a) and op in ('ADD', 'MULTIPLY', 'SUBTRACT', 'DIVIDE'): return {'ADD': lambda x, y: x + y, 'MULTIPLY': lambda x, y: x * y, 'SUBTRACT': lambda x, y: x - y, 'DIVIDE': lambda x, y: x / y}[op](*a)
        return self.once(('m', op, *a), lambda: self.fill(self.N('ShaderNodeMath', operation=op), a))
    def once(self, key, make):   # the same sum is only worked out once
        key = tuple(v.as_pointer() if hasattr(v, 'as_pointer') else v for v in key)
        if key not in self.made: self.made[key] = make()
        return self.made[key]
    def fill(self, n, a): [self.put(v, n.inputs[i]) for i, v in enumerate(a)]; return n.outputs[0]
    def add(self, *a): return a[0] if len(a) == 1 else self.m('ADD', a[0], self.add(*a[1:]))
    def mul(self, *a): return a[0] if len(a) == 1 else self.m('MULTIPLY', a[0], self.mul(*a[1:]))
    def sub(self, a, b): return self.m('SUBTRACT', a, b)
    def div(self, a, b): return self.m('DIVIDE', a, b)
    def mn(self, a, b): return self.m('MINIMUM', a, b)
    def mx(self, a, b): return self.m('MAXIMUM', a, b)
    def ab(self, a): return self.m('ABSOLUTE', a)
    def pw(self, a, b): return self.m('POWER', self.mx(a, 0.), b)
    def gt(self, a, b): return self.m('GREATER_THAN', a, b)
    def lt(self, a, b): return self.m('LESS_THAN', a, b)
    def cl(self, v, a=0., b=1.): return self.mn(self.mx(v, a), b)
    def sw(self, f, a, b): return self.add(self.mul(self.sub(1., f), a), self.mul(f, b))
    def ease(self, v, a, b):   # smooth 0 to 1 as v goes from a to b
        t = self.cl(self.div(self.sub(v, a), self.sub(b, a))); return self.mul(t, t, self.sub(3., self.mul(2., t)))
    def gauss(self, t): return self.m('EXPONENT', self.mul(t, t, -1.))
    def xyz(self, a, b, c):
        return self.once(('xyz', a, b, c), lambda: self.fill(self.N('ShaderNodeCombineXYZ'), (a, b, c)))
    def sep(self, v): return self.once(('sep', v), lambda: self.fill(self.N('ShaderNodeSeparateXYZ'), (v,)).node.outputs[:3])
    def rnd(self, i, a=0., b=1.):
        c = self.N('FunctionNodeInputInt'); c.integer = i; n = self.N('FunctionNodeRandomValue', data_type='FLOAT'); f = [s for s in n.inputs if s.type == 'VALUE']; f[0].default_value = a; f[1].default_value = b
        self.L(c.outputs[0], n.inputs['ID']); self.L(self.gi['Seed'], n.inputs['Seed']); return [o for o in n.outputs if o.type == 'VALUE'][0]
    def choose(self, sock, names):
        n = self.N('GeometryNodeMenuSwitch', data_type='INT'); n.enum_items.clear()
        for i, q in enumerate(names): n.enum_items.new(q); n.inputs[q].default_value = i
        self.L(self.gi[sock], n.inputs[0]); return n.outputs[0]
    def pick(self, idx, *v):
        n = self.N('GeometryNodeIndexSwitch', data_type='FLOAT'); [n.index_switch_items.new() for _ in v[2:]]; self.L(idx, n.inputs[0]); [self.put(q, n.inputs[i + 1]) for i, q in enumerate(v)]; return n.outputs[0]
    def noise(self, p, f, det=2., o=0.):   # about -1 to 1
        off = [self.rnd(q, 0., 60.) for q in (1, 2, 3)]; n = self.N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 1.; n.inputs['Detail'].default_value = det
        f = f if isinstance(f, tuple) else (f,) * 3; self.L(self.xyz(*(self.add(self.mul(v, f[q]), off[q], o * (q + 1)) for q, v in enumerate(p))), n.inputs['Vector']); return self.mul(self.sub(n.outputs[0], .5), 2.4)
    def cells(self, p, size, smooth=.2):   # distance to the middle of each dent
        v = self.N('ShaderNodeTexVoronoi', voronoi_dimensions='3D', feature='SMOOTH_F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = .9; v.inputs['Smoothness'].default_value = smooth
        size = size if isinstance(size, tuple) else (size,) * 3; self.L(self.xyz(*(self.add(self.div(q, size[w]), self.rnd(w + 5, 0., 60.)) for w, q in enumerate(p))), v.inputs['Vector']); return v.outputs['Distance']
    def keep(self, geo, vals, domain='POINT'):   # stores values so that later nodes see the originals
        c = self.N('GeometryNodeCaptureAttribute', domain=domain); [c.capture_items.new('FLOAT', q) for q in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[q]) for q, v in vals.items()]; return c.outputs[0], c.outputs
    def move(self, geo, pos): n = self.N('GeometryNodeSetPosition'); self.L(geo, n.inputs['Geometry']); self.L(pos, n.inputs['Position']); return n.outputs[0]
    def store(self, geo, name, v, t='FLOAT', domain='POINT'):
        q = self.N('GeometryNodeStoreNamedAttribute', data_type=t, domain=domain); q.inputs['Name'].default_value = name; self.L(geo, q.inputs['Geometry']); self.L(v, next(s for s in q.inputs if s.name == 'Value' and s.enabled)); return q.outputs[0]
    def named(self, name): n = self.N('GeometryNodeInputNamedAttribute', data_type='FLOAT'); n.inputs['Name'].default_value = name; return n.outputs['Attribute']
    def on_face(self, v): n = self.N('GeometryNodeFieldOnDomain', data_type='FLOAT', domain='FACE'); self.L(v, n.inputs[0]); return n.outputs[0]
    def paint(self, geo, mat, where=None):
        n = self.N('GeometryNodeSetMaterial'); self.L(geo, n.inputs['Geometry']); self.L(self.gi[mat], n.inputs['Material'])
        if where is not None: self.L(where, n.inputs['Selection'])
        return n.outputs[0]
    def finish(self, geo, smooth, angle):
        n = self.N('GeometryNodeSetShadeSmooth'); self.L(geo, n.inputs[0]); self.L(smooth, n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); geo = n.outputs[0]
        n = self.N('GeometryNodeSetShadeSmooth', domain='EDGE'); self.L(geo, n.inputs[0]); self.L(self.lt(self.N('GeometryNodeInputMeshEdgeAngle').outputs[0], angle), n.inputs['Shade Smooth'] if 'Shade Smooth' in n.inputs else n.inputs[2]); self.L(n.outputs[0], self.N('NodeGroupOutput').inputs[0])
    def curve(self, v, vals):   # a smooth line through evenly spaced values, as v goes from 0 to 1
        return self.once(('curve', v, *vals), lambda: self.curve_(v, vals))
    def curve_(self, v, vals):
        n = self.N('ShaderNodeFloatCurve'); c = n.mapping; c.use_clip = False; p = c.curves[0].points; k = len(vals) - 1
        p[0].location = (0., vals[0]); p[1].location = (1., vals[-1])
        for i in range(1, k): p.new(i / k, vals[i])
        for q in p: q.handle_type = 'AUTO'
        c.update(); self.L(self.cl(v), n.inputs['Value']); return n.outputs[0]
    def vm(self, op, a, b=None, scale=None):
        n = self.N('ShaderNodeVectorMath', operation=op); self.put(a, n.inputs[0]); self.put(b, n.inputs[1]) if b is not None else None; self.put(scale, n.inputs['Scale']) if scale is not None else None
        return n.outputs['Value'] if op in ('LENGTH', 'DOT_PRODUCT', 'DISTANCE') else n.outputs[0]
    def hold(self, geo, **vals):   # like keep, for vectors
        c = self.N('GeometryNodeCaptureAttribute'); [c.capture_items.new('VECTOR', k) for k in vals]; self.L(geo, c.inputs[0]); [self.put(v, c.inputs[k]) for k, v in vals.items()]; return c.outputs[0], c.outputs
    def index(self): return self.once(('GeometryNodeInputIndex',), lambda: self.N('GeometryNodeInputIndex').outputs[0])
    def here(self): return self.once(('GeometryNodeInputPosition',), lambda: self.N('GeometryNodeInputPosition').outputs[0])
    def normal(self): return self.once(('GeometryNodeInputNormal',), lambda: self.N('GeometryNodeInputNormal').outputs[0])
    def flip(self, geo): n = self.N('GeometryNodeFlipFaces'); self.L(geo, n.inputs[0]); return n.outputs[0]
    def on_surface(self, geo, uv, value, at):   # the value of a surface at a place on its map
        n = self.N('GeometryNodeSampleUVSurface', data_type='FLOAT_VECTOR'); self.L(geo, n.inputs['Mesh']); self.L(value, n.inputs['Value']); self.L(uv, n.inputs['UV Map'] if 'UV Map' in n.inputs else n.inputs['Source UV Map']); self.L(at, n.inputs['Sample UV']); return n.outputs[0]



def new(name, g, col, **k):
    o = bpy.data.objects.new(name, bpy.data.meshes.new(name)); col.objects.link(o); md = o.modifiers.new(g.name, 'NODES'); md.node_group = g; setin(md, **k); return o


def setin(md, **k):
    ids = {s.name: s.identifier for s in md.node_group.interface.items_tree if s.item_type == 'SOCKET' and s.in_out == 'INPUT'}
    for n, v in k.items(): getattr(md.properties.inputs, ids[n.replace('_', ' ')]).value = v


def swap(q, f, a, b):
    n = q.N('GeometryNodeSwitch', input_type='GEOMETRY'); q.L(f, n.inputs[0]); q.L(a, n.inputs[1]) if a else None; q.L(b, n.inputs[2]) if b else None; return n.outputs[0]


def join(q, *geo):
    j = q.N('GeometryNodeJoinGeometry'); [q.L(a, j.inputs[0]) for a in geo[::-1]]; return j.outputs[0]


CORNERS = ('Bottom left', 'Bottom right', 'Top left', 'Top right')   # as seen from the front


def build():
    g, I, S = group('Limestone block')
    p = I.new_panel('Size'); S(p, 'Length', 'Float', .32, .03, 4, 'DISTANCE', 'Along the wall'); S(p, 'Depth', 'Float', .20, .03, 3, 'DISTANCE', 'Into the wall'); S(p, 'Height', 'Float', .11, .015, 1.5, 'DISTANCE', 'The thickness of the bed of rock it came from')
    p = I.new_panel('Fitted corners'); [S(p, n, 'Vector', tip='Moves one corner of the front, along X and Z, to fit the block to its neighbours') for n in CORNERS]
    p = I.new_panel('Shape'); S(p, 'Seed', 'Int', 1, 0, 100000, tip='A different block for each number'); S(p, 'Out of square', 'Float', .5, 0, 1, 'FACTOR', 'Split with a hammer, so the ends are never quite straight'); S(p, 'Broken corners', 'Float', .5, 0, 1, 'FACTOR'); S(p, 'Edge chips', 'Float', .5, 0, 1, 'FACTOR', 'From the hammer, and from handling')
    p = I.new_panel('Surface'); S(p, 'Split faces', 'Float', .6, 0, 1, 'FACTOR', 'How rough the broken sides are'); S(p, 'Layers', 'Float', .5, 0, 1, 'FACTOR', 'Thin beds that stand out along the sides'); S(p, 'Bed roughness', 'Float', .5, 0, 1, 'FACTOR', 'The natural top and underside'); S(p, 'Fossils', 'Float', .3, 0, 1, 'FACTOR', 'Shells on the top and underside. Hero only'); S(p, 'Soot', 'Float', 0., 0, 1, 'FACTOR', 'Smoke black on the front, which faces -Y'); S(p, 'Hero spacing', 'Float', .001, .0005, .02, 'DISTANCE', 'Between points at Hero. Raise it when there are hundreds of blocks'); S(p, 'Depth spacing', 'Float', 1., 1, 8, None, 'Times wider going into the wall, where nobody can see')
    p = I.new_panel('Materials'); S(p, 'Limestone', 'Material')
    menu = S(None, 'Detail', 'Menu', tip='Hero for close-ups, Standard for a few metres away, Background for filling a scene')
    q = Nodes(g); gi, m, add, mul, sub, div, mn, mx, ab, cl, ease, pick, noise, xyz, sep = q.gi, q.m, q.add, q.mul, q.sub, q.div, q.mn, q.mx, q.ab, q.cl, q.ease, q.pick, q.noise, q.xyz, q.sep; lvl = q.choose('Detail', ('Hero', 'Standard', 'Background')); hero = q.lt(lvl, .5); mid = q.lt(lvl, 1.5); fl = lambda v: m('FLOOR', v)
    dims = [gi['Length'], gi['Depth'], gi['Height']]; half = [mul(d, .5) for d in dims]; step = pick(lvl, mx(gi['Hero spacing'], div(mx(dims[0], dims[1]), 420.)), .012, .2); cu = q.N('GeometryNodeMeshCube'); q.L(xyz(*dims), cu.inputs[0]); [q.L(cl(add(m('ROUND', div(d, mul(step, gi['Depth spacing']) if i == 1 else step)), 1.), pick(lvl, 8., 4., 2.), 440.), cu.inputs[i + 1]) for i, d in enumerate(dims)]
    P = sep(q.here()); N = [q.on_face(v) for v in sep(q.normal())]; geo, C = q.keep(cu.outputs[0], dict(x=P[0], y=P[1], z=P[2])); x, y, z = C['x'], C['y'], C['z']; a = [mx(sub(h, ab(v)), 0.) for h, v in zip(half, (x, y, z))]   # how far in from each pair of faces
    on = [q.lt(v, 1e-5) for v in a]; bed = on[2]; side = cl(add(on[0], on[1])); u = add(x, y)   # u runs round the sides
    # broken off with a hammer: each side leans and turns a little, and corners go missing
    oos = gi['Out of square']; r = lambda i, s: q.rnd(i, -s, s); lean = lambda i, at, axis_sign: 0.
    sx, sy = m('SIGN', x), m('SIGN', y); ends = add(mul(q.gt(x, 0.), add(mul(r(11, .16), y), mul(r(12, .20), z))), mul(q.lt(x, 0.), add(mul(r(13, .16), y), mul(r(14, .20), z)))); fronts = add(mul(q.gt(y, 0.), add(mul(r(15, .05), x), mul(r(16, .22), z))), mul(q.lt(y, 0.), add(mul(r(17, .03), x), mul(r(18, .14), z)))); wedge = add(mul(r(19, .012), x), mul(r(20, .012), y))
    far = lambda v, h: cl(div(ab(v), h)); X = add(x, mul(ends, oos, far(x, half[0]))); Y = add(y, mul(fronts, oos, far(y, half[1]))); Z = add(z, mul(wedge, oos, far(z, half[2])))
    small = mn(mn(dims[0], dims[1]), mul(dims[2], 1.6)); gone = 0.   # each corner may be cut by a rough, steep plane
    for i, (cx, cy) in enumerate(((1, 1), (1, -1), (-1, 1), (-1, -1))):
        t = q.rnd(30 + i, .35, 1.2); n = m('SQRT', add(1., mul(t, t))); depth = mul(small, gi['Broken corners'], q.pw(q.rnd(40 + i, 0., 1.), 2.), .62); tilt = q.rnd(50 + i, -.35, .35); d = sub(div(add(mul(sub(half[0], mul(x, float(cx))), 1.), mul(sub(half[1], mul(y, float(cy))), t)), n), add(depth, mul(z, tilt, q.gt(depth, .004)))); cut = mul(mx(mul(d, -1.), 0.), q.gt(depth, .003)); X = sub(X, mul(cut, div(float(cx), n))); Y = sub(Y, mul(cut, div(mul(t, float(cy)), n))); gone = add(gone, q.gt(cut, 1e-5))
    gone = cl(gone); geo = q.move(geo, xyz(X, Y, Z)); at0 = sep(q.here()); nr = sep(q.normal()); geo, F = q.keep(geo, dict(x=at0[0], y=at0[1], z=at0[2], nx=nr[0], ny=nr[1], nz=nr[2], gone=gone, bed=bed, side=side)); at = (F['x'], F['y'], F['z']); bed, side, gone = F['bed'], F['side'], F['gone']
    # the split sides: broad hollows and flat facets, and beds that broke back unevenly
    bend = mul(noise(at, 5., 2., 3.), .006); h1, h2 = .021, .0062; k1, k2 = fl(div(add(at[2], bend, q.rnd(61, 0., .02)), h1)), fl(div(add(at[2], mul(bend, .6), q.rnd(62, 0., .006)), h2)); broad = noise(at, 7., 2., 13.); facet = sub(q.cells(at, (.075, .075, .05), .02), .45); L1 = noise((at[0], at[1], mul(k1, 3.71)), 9., 1., 17.); L2 = noise((at[0], at[1], mul(k2, 2.93)), 16., 1., 19.); rough = noise(at, 75., 5., 23.); fine = noise(at, 330., 3., 29.)
    seam = mul(q.gauss(div(sub(m('FRACT', div(add(at[2], bend, q.rnd(61, 0., .02)), h1)), .02), .07)), cl(add(.25, mul(noise(at, 8., 2., 31.), 1.2)))); layers = gi['Layers']
    split = add(mul(gi['Split faces'], add(mul(broad, .0065), mul(facet, .011), mul(rough, .0016, mid), mul(fine, .00035, hero))), mul(layers, mid, add(mul(L1, .0046), mul(L2, .0013), mul(seam, -.0042)))); keep = cl(div(sub(mul(dims[2], .5), ab(at[2])), .004))
    # the natural beds: nearly flat, with shallow hollows, pits, and shells
    pits = mul(cl(mul(sub(noise(at, 60., 3., 37.), .55), 2.)), -.0016); flat = mul(gi['Bed roughness'], add(mul(noise(at, 6., 3., 41.), .0024), mul(rough, .0007, mid), mul(pits, mid), mul(fine, .00025, hero)))
    crowd = cl(mul(add(noise(at, 13., 2., 71.), -.62, mul(gi['Fossils'], 1.25)), 2.2))   # shells lie in drifts, where the current left them
    def shells(cell, seed, share):   # the place of each point on its nearest shell: across, along from the hinge, and whether one is there
        v = q.N('ShaderNodeTexVoronoi', voronoi_dimensions='2D', feature='F1'); v.inputs['Scale'].default_value = 1.; v.inputs['Randomness'].default_value = 1.; px, py = add(div(at[0], cell), q.rnd(seed, 0., 60.), mul(q.gt(at[2], 0.), 9.)), add(div(at[1], cell), q.rnd(seed + 1, 0., 60.)); q.L(xyz(px, py, 0.), v.inputs['Vector']); c = q.N('FunctionNodeSeparateColor'); q.L(v.outputs['Color'], c.inputs[0]); pl = sep(v.outputs['Position']); lx, ly = sub(px, pl[0]), sub(py, pl[1]); t = mul(c.outputs[1], math.tau); ca, sa = m('COSINE', t), m('SINE', t); size = add(.20, mul(c.outputs[2], .22)); return div(add(mul(lx, ca), mul(ly, sa)), size), div(sub(mul(ly, ca), mul(lx, sa)), size), mul(q.lt(c.outputs[0], mul(crowd, share)), hero, bed), size
    sx1, sy1, there, _ = shells(.027, 71, .62); sx1 = add(sx1, mul(noise(at, 160., 2., 73.), .05)); rr = m('SQRT', add(mul(sx1, sx1, .72), mul(sy1, sy1, 1.25))); body = mul(cl(mul(sub(1., rr), 3.2)), ease(sy1, -.62, -.44), there); belly = mul(m('SQRT', cl(sub(1., mul(rr, rr)))), body); ribs = mul(m('COSINE', mul(m('ARCTAN2', sx1, add(sy1, .85)), 24.)), body, ease(sy1, -.5, .1)); dome = body
    tx, ty, bits, _ = shells(.0105, 75, .85); ring = mul(q.gauss(div(sub(m('SQRT', add(mul(tx, tx), mul(ty, ty, 1.6))), .72), .15)), q.gt(ty, -.15), bits, sub(1., body))   # broken edges of shells, seen end on
    shell = add(mul(belly, .00095), mul(ribs, .00042), mul(ring, .00042), mul(q.gauss(div(sub(rr, 1.02), .08)), there, q.gt(sy1, -.5), -.00028)); flat = add(flat, mul(noise(at, 26., 4., 77.), .0011, mid, gi['Bed roughness']))
    # the edges: knocked off unevenly, more in some places than others
    A = [mx(sub(h, ab(c)), 0.) for h, c in zip(half, (C['x'], C['y'], C['z']))]; lo = mn(mn(A[0], A[1]), A[2]); hi = mx(mx(A[0], A[1]), A[2]); second = q.sw(gone, sub(add(*A), add(lo, hi)), A[2]); bite = mul(gi['Edge chips'], add(.0022, mul(cl(add(.10, mul(noise(at, 17., 2., 43.), .9))), .0135), mul(cl(noise(at, 52., 2., 47.)), .0040))); bite = mn(bite, mul(dims[2], .22)); chip = mul(mx(sub(bite, second), 0.), .62)
    push = add(mul(side, split), mul(bed, sub(1., side), add(flat, shell))); inner = [mul(m('SIGN', c), cl(sub(1., div(b, mx(bite, 1e-5)))), sub(1., gone) if i < 2 else 1.) for i, (c, b) in enumerate(zip((C['x'], C['y'], C['z']), A))]; geo = q.move(geo, xyz(*(sub(add(c, mul(push, n)), mul(chip, w)) for c, n, w in zip(at, (F['nx'], F['ny'], mul(F['nz'], sub(1., mul(side, .75)))), inner))))
    # exactly the size asked for
    st = q.N('GeometryNodeAttributeStatistic', data_type='FLOAT_VECTOR', domain='POINT'); q.L(geo, st.inputs[0]); q.L(q.N('GeometryNodeInputPosition').outputs[0], next(s for s in st.inputs if s.name == 'Attribute' and s.enabled)); low, high = (sep(next(o for o in st.outputs if o.name == k and o.enabled)) for k in ('Min', 'Max')); now = sep(q.N('GeometryNodeInputPosition').outputs[0]); part = [div(sub(c, s), mx(sub(e, s), 1e-5)) for c, s, e in zip(now, low, high)]; fit = [sep(gi[n]) for n in CORNERS]; across = lambda k: q.sw(part[2], q.sw(part[0], fit[0][k], fit[1][k]), q.sw(part[0], fit[2][k], fit[3][k])); geo = q.move(geo, xyz(add(mul(sub(part[0], .5), dims[0]), across(0)), mul(sub(part[1], .5), dims[1]), add(mul(sub(part[2], .5), dims[2]), across(2))))
    fb = q.gt(ab(N[2]), .5); fe = q.gt(ab(N[0]), .5); geo, G = q.keep(geo, dict(fb=fb, fe=fe)) if False else (geo, None); of = [q.rnd(80 + i, 0., 5.) for i in range(3)]; nn = [ab(q.on_face(v)) for v in (F['nx'], F['ny'], F['nz'])]; top = mul(q.gt(nn[2], nn[0]), q.gt(nn[2], nn[1])); end = q.gt(nn[0], nn[1]); U = add(q.sw(top, q.sw(end, at[0], add(at[1], 3.)), at[0]), of[0]); V = add(q.sw(top, at[2], add(at[1], 7.)), of[1])
    geo = q.store(geo, 'UVMap', xyz(U, V, 0.), 'FLOAT2', 'CORNER'); hollow = cl(add(mul(seam, side, layers, mid, 1.1), mul(cl(mul(sub(mul(L1, -1.), .25), 1.1)), side, layers), mul(pits, bed, -330.), mul(q.gauss(div(sub(rr, 1.02), .08)), there, .45)))
    front = cl(mul(F['ny'], -1.)); smoke = cl(mul(gi['Soot'], add(.30, mul(front, .95), mul(noise(at, 9., 3., 53.), .18))))
    for name, val in (('wear', cl(add(mul(div(chip, .004), .8), mul(gone, .10)))), ('cavity', hollow), ('bed', mul(bed, sub(1., mul(side, .5)))), ('shell', cl(add(mul(dome, .8), ring))), ('soot', smoke)): geo = q.store(geo, name, val)
    q.finish(q.paint(geo, 'Limestone'), q.gt(dims[0], 0.), .9); menu.default_value = 'Hero'; return g
