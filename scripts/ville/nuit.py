# Fenetres de nuit : derriere chaque vitre, une piece calculee dans le shader (sol, plafond, murs, meubles, stores).
# Marche sur n'importe quelle facade verticale : tout part de la position dans l'objet, pas des UV.
import bpy, math
from chemins import RACINE
class X:
    """expression numerique -> noeuds Math"""
    def __init__(s, g, v): s.g, s.v = g, v
    def __add__(a, b): return a.g.m('ADD', a, b)
    __radd__ = __add__
    def __mul__(a, b): return a.g.m('MULTIPLY', a, b)
    __rmul__ = __mul__
    def __sub__(a, b): return a.g.m('SUBTRACT', a, b)
    def __rsub__(a, b): return a.g.m('SUBTRACT', b, a)
    def __truediv__(a, b): return a.g.m('DIVIDE', a, b)
    def __rtruediv__(a, b): return a.g.m('DIVIDE', b, a)
    def __neg__(a): return a.g.m('MULTIPLY', a, -1)
    def __gt__(a, b): return a.g.m('GREATER_THAN', a, b)
    def __lt__(a, b): return a.g.m('LESS_THAN', a, b)
class G:
    """constructeur de graphe sur un arbre de noeuds"""
    def __init__(s, t): s.t = t
    def n(s, k, **kw):
        q = s.t.nodes.new(k if k.startswith("Node") else 'ShaderNode' + k)
        for a, v in kw.items(): setattr(q, a, v)
        return q
    def lie(s, i, v):
        v = v.v if isinstance(v, X) else v
        if hasattr(v, "is_output"): s.t.links.new(v, i)
        elif hasattr(i.default_value, "__len__") and not hasattr(v, "__len__"): i.default_value = [v] * len(i.default_value)
        else: i.default_value = v
    def m(s, op, *a, clamp=False):
        q = s.n('Math', operation=op, use_clamp=clamp); [s.lie(q.inputs[i], v) for i, v in enumerate(a)]; return X(s, q.outputs[0])
    def f(s, x): return s.m('FLOOR', x)
    def fr(s, x): return s.m('FRACT', x)
    def ab(s, x): return s.m('ABSOLUTE', x)
    def mn(s, *a): r = a[0]; [r := s.m('MINIMUM', r, b) for b in a[1:]]; return r
    def mx(s, *a): r = a[0]; [r := s.m('MAXIMUM', r, b) for b in a[1:]]; return r
    def sel(s, c, a, b): return c * a + (1 - c) * b          # c vaut 0 ou 1
    def liss(s, x, a, b, y0=0, y1=1): q = s.n('MapRange', interpolation_type='SMOOTHSTEP'); [s.lie(q.inputs[i], v) for i, v in enumerate((x, a, b, y0, y1))]; return X(s, q.outputs[0])
    def xyz(s, v): q = s.n('SeparateXYZ'); s.lie(q.inputs[0], v); return [X(s, o) for o in q.outputs]
    def vec(s, x, y, z=0): q = s.n('CombineXYZ'); [s.lie(q.inputs[i], v) for i, v in enumerate((x, y, z))]; return q.outputs[0]
    def alea(s, x, y, z, w=0):
        q = s.n('TexWhiteNoise', noise_dimensions='4D'); s.lie(q.inputs['Vector'], s.vec(x, y, z)); s.lie(q.inputs['W'], w); c = s.n('SeparateColor'); s.t.links.new(q.outputs['Color'], c.inputs[0]); return [X(s, o) for o in c.outputs] + [X(s, q.outputs['Value'])]
    def mix(s, f, a, b, mode='MIX'): q = s.n('Mix', data_type='RGBA', blend_type=mode); s.lie(q.inputs[0], f); s.lie(q.inputs[6], (*a, 1) if isinstance(a, tuple) and len(a) == 3 else a); s.lie(q.inputs[7], (*b, 1) if isinstance(b, tuple) and len(b) == 3 else b); return q.outputs[2]
    def gris(s, x): return s.vec(x, x, x)
def groupe():
    """groupe "Nuit" : renvoie la couleur emise par la piece vue a travers la vitre"""
    if "Nuit" in bpy.data.node_groups: return bpy.data.node_groups["Nuit"]
    t = bpy.data.node_groups.new("Nuit", 'ShaderNodeTree'); I = t.interface
    for nom, d in (("Etage", 3.6), ("Base", 0.), ("Largeur", 4.), ("Profondeur", 6.), ("Allume", .5), ("Chaud", .4), ("Force", 1.), ("Boutique", 0.), ("Graine", 0.), ("Decalage", 0.)): I.new_socket(nom, in_out='INPUT', socket_type='NodeSocketFloat').default_value = d
    I.new_socket("Couleur", in_out='OUTPUT', socket_type='NodeSocketColor'); I.new_socket("Lum", in_out='OUTPUT', socket_type='NodeSocketFloat')
    g = G(t); e = g.n('NodeGroupInput'); E = {o.name: X(g, o) for o in e.outputs if o.name}; tc = g.n('TexCoord'); oi = g.n('ObjectInfo'); ge = g.n('NewGeometry'); ra = X(g, oi.outputs['Random'])
    def objet(v, typ): q = g.n('VectorTransform', vector_type=typ, convert_from='WORLD', convert_to='OBJECT'); g.lie(q.inputs[0], v); return q.outputs[0]
    px, py, pz = g.xyz(objet(ge.outputs['Position'], 'POINT')); nx, ny, _ = g.xyz(objet(ge.outputs['True Normal'], 'NORMAL')); vx, vy, vz = g.xyz(objet(ge.outputs['Incoming'], 'VECTOR'))
    ln = g.mx(g.m('SQRT', nx * nx + ny * ny), .001); nx, ny = nx / ln, ny / ln; tx, ty = -ny, nx                  # base de la facade : T horizontal, N vers l'exterieur
    dx = -(vx * tx + vy * ty); dy = g.mx(vx * nx + vy * ny, .02); dz = -vz
    u = px * tx + py * ty + E["Decalage"]; v = pz - E["Base"]; W, H, D = E["Largeur"], E["Etage"], E["Profondeur"]; Hc = H - .55
    i, j = g.f(u / W), g.f(v / H); x0 = u - i * W; z0 = g.mn(v - j * H, Hc); face = g.f(nx * 3 + 3.5) + g.f(ny * 3 + 3.5) * 9; gr = ra * 733 + E["Graine"]
    r1, r2, r3, r4 = g.alea(i, j, face, gr); e1, e2, e3, _ = g.alea(j, face, 5.5, gr); 
    ax = g.sel(dx > 0, W - x0, x0) / g.mx(g.ab(dx), .001); az = g.sel(dz > 0, Hc - z0, z0) / g.mx(g.ab(dz), .001); ay = D * (.55 + .45 * r3) / dy
    tt = g.mn(ax, az, ay); hx, hy, hz = x0 + dx * tt, dy * tt, z0 + dz * tt; vert = az < g.mn(ax, ay); fond = ay < g.mn(ax, az); haut = vert * (dz > 0); bas = vert * (dz < 0)
    # teintes : bureaux neutres, logements chauds, quelques pieces froides ou vertes
    ct = g.n('ValToRGB'); g.lie(ct.inputs[0], r2 * .62 + E["Chaud"] * .62 - .12); cr = ct.color_ramp; cr.interpolation = 'LINEAR'; pal = [(0, (.70, .90, 1)), (.22, (.86, 1, .95)), (.45, (1, .93, .80)), (.68, (1, .80, .54)), (1, (1, .60, .30))]
    cr.elements[0].position, cr.elements[0].color = pal[0][0], (*pal[0][1], 1); cr.elements[-1].position, cr.elements[-1].color = pal[-1][0], (*pal[-1][1], 1)
    for p, c in pal[1:-1]: cr.elements.new(p).color = (*c, 1)
    # meubles : cases aleatoires au sol et sur le mur du fond
    m1, m2, m3, _ = g.alea(g.f(hx / .8), g.f(hy / 1.1), j + i * 17, gr); f1, f2, f3, _ = g.alea(g.f(hx / (.62 - .20 * E["Boutique"])), g.f(hz / .40), j * 3 + i * 11, gr + 3)
    sol = g.mix(g.gris(r3), (.30, .29, .27), (.34, .20, .10)); sol = g.mix((m1 > .55) * .60, sol, g.mix(m2, (.62, .60, .55), (.12, .11, .10)))
    mur = g.mix(r4, (.72, .70, .64), (.50, .52, .55)); ray = (hz < 2.0) * (f1 > .35 + .12 * E["Boutique"]); fo = g.n('CombineColor', mode='HSV'); g.lie(fo.inputs[0], f2); g.lie(fo.inputs[1], .16 + .22 * E["Boutique"] * f3); g.lie(fo.inputs[2], .24 + f3 * .52); mur = g.mix(ray * fond * .52, mur, fo.outputs[0])
    lum = .38 + .62 * g.liss(hz, 0, Hc) ; lum = lum * (.55 + .45 * g.liss(hy, 0, 2.5)); pan = (g.fr(hx / 1.7 + .2) < .22) * (g.fr(hy / 1.5) < .82) * haut
    c = g.mix(vert, mur, g.mix(haut, sol, (.78, .77, .74))); c = g.mix(1.0, c, g.gris(lum + pan * 7), 'MULTIPLY')
    # stores ou rideaux tires en partie
    st = (r1 * 7.31); st = g.fr(st); baisse = g.sel(st > .45 + .5 * E["Boutique"], g.fr(st * 9.7) * .9 + .1, 0); store = z0 > Hc * (1 - baisse); lame = .55 + .45 * g.m('SINE', z0 * 42); c = g.mix(store, c, g.gris(.34 * (.75 + .25 * lame)))
    # rideaux de cote (logements)
    # allume ou non : par etage puis par piece
    pr = E["Allume"] * (.45 + 1.1 * e1); on = r1 < pr; niv = (.45 + 1.1 * r4 * r4) * (.7 + .6 * e2); veil = .012 + .05 * (r3 > .8)
    L = g.sel(on, niv, veil) * E["Force"]; c = g.mix(1.0, c, ct.outputs[0], 'MULTIPLY'); q = g.n('VectorMath', operation='SCALE'); g.lie(q.inputs[0], c); g.lie(q.inputs['Scale'], L)
    od = g.n('OutputAOV', aov_name="ordre"); g.lie(od.inputs['Color'], g.vec(g.alea(i, j, face, gr + 57)[3], 1, 0))          # passe "ordre" : (tour d'allumage de la piece, fenetre, enseigne)
    s = g.n('NodeGroupOutput'); t.links.new(q.outputs[0], s.inputs[0]); g.lie(s.inputs[1], L); return t
def noeud(g, **kw):
    q = g.n('Group'); q.node_tree = groupe()
    for k, v in kw.items(): g.lie(q.inputs[k], v)
    return q
def vitre(nom, rug=.05, base=(.012, .014, .016), **kw):
    """materiau de vitre : reflet net + piece eclairee derriere"""
    if nom in bpy.data.materials: return bpy.data.materials[nom]
    m = bpy.data.materials.new(nom); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = G(t); q = noeud(g, **kw); b = g.n('BsdfPrincipled'); b.inputs['Base Color'].default_value = (*base, 1); b.inputs['Roughness'].default_value = rug; b.inputs['Specular IOR Level'].default_value = .6; t.links.new(q.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; o = g.n('OutputMaterial'); t.links.new(b.outputs[0], o.inputs[0]); m.cycles.emission_sampling = 'NONE'; return m
