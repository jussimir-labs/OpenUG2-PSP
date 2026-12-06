"""Indexed triangle lists -> triangle strips, for the PSP's GE.

On a real PSP an indexed vertex costs ~220 ns and a vertex of a plain strip
~50 ns (tools/psp-bench, reports/psp-bench-psp3000.json: the GE keeps no
vertex cache), so the city draws strips: each batch one strip, its pieces
joined by repeating the last vertex of one and the first of the next (the
triangles between them have no area and draw no pixel).

The viewer draws with face culling off, so a strip's alternating winding
does not matter: pieces are joined without parity fixes and a piece may
be grown from both ends.

stripify reorders the triangles for long strips; in_order keeps their order
(~3 vertices a triangle), for blends, whose overlaps depend on it.

A strip leaves a triangle a, b, c by its edge b-c. Where no triangle is left
on that edge but one is on a-c, stripify turns: a, b, a, c (a repeated: a
triangle with no area, +1 vertex) and goes on from a-c, instead of ending
the piece there (a join and a new piece's first two vertices: +4). On the
city's batches drawn without culling (9 in 10 of its vertices) the strips
came to 2.03 vertices a triangle without turns and 1.67 with them, the same
triangles (check): a sixth less for the GE to transform, to load and to keep.
stripify_plain is the one without turns; oriented cuts stripify's pieces by
the triangles' windings (culled batches: 2.5 vertices a triangle before).
"""
from collections import Counter, defaultdict


def _components(tris):
    """The triangles in groups joined by shared edges (a strip never leaves one)."""
    parent = list(range(len(tris)))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    seen = {}
    for k, (a, b, c) in enumerate(tris):
        for e in ((a, b), (b, c), (c, a)):
            e = (min(e), max(e))
            if e in seen:
                parent[find(k)] = find(seen[e])
            else:
                seen[e] = k
    groups = defaultdict(list)
    for k, t in enumerate(tris):
        groups[find(k)].append(t)
    return list(groups.values())


def _build_adj(tris):
    """Build edge -> [tri indices] and per-triangle neighbour lists + initial degrees."""
    edges = {}
    for k, (a, b, c) in enumerate(tris):
        e0 = (a, b) if a < b else (b, a)
        e1 = (b, c) if b < c else (c, b)
        e2 = (c, a) if c < a else (a, c)
        for e in (e0, e1, e2):
            lst = edges.get(e)
            if lst is None:
                edges[e] = [k]
            else:
                lst.append(k)
    n = len(tris)
    adj = [[] for _ in range(n)]
    deg = [0] * n
    for lst in edges.values():
        if len(lst) == 2:
            u, v = lst
            adj[u].append(v)
            adj[v].append(u)
            deg[u] += 1
            deg[v] += 1
        elif len(lst) > 2:
            for u in lst:
                for v in lst:
                    if u != v:
                        adj[u].append(v)
                        deg[u] += 1
    return edges, adj, deg


def _turning(tris, thin, _adj=None):
    """Strip pieces with turns. thin: turn also where the triangle aside has
    fewer free neighbours than the one ahead (left for later it would end a
    piece); else only where nothing is ahead."""
    if _adj is None:
        edges, adj, deg = _build_adj(tris)
    else:
        edges, adj, base_deg = _adj
        deg = base_deg.copy()
    used = bytearray(len(tris))

    def mark(m):
        used[m] = 1
        for nb in adj[m]:
            deg[nb] -= 1

    def take(a, b):
        """The unused triangle on edge a-b with the fewest free neighbours, and that count."""
        lst = edges.get((a, b) if a < b else (b, a))
        if not lst:
            return None, 4
        best, score = None, 4
        for m in lst:
            if not used[m]:
                s = deg[m]
                if s < score:
                    best, score = m, s
        return best, score

    def grow(seq):
        while True:
            a, b, c = seq[-3], seq[-2], seq[-1]
            ahead, s1 = take(b, c)
            aside, s2 = take(a, c)
            if ahead is None and aside is None:
                return seq
            if ahead is None or (thin and aside is not None and s2 < s1):
                if len(seq) == 3:
                    seq[0], seq[1] = b, a      # the piece's only triangle so far: turned round, no vertex more
                else:
                    seq.insert(len(seq) - 1, a)   # ..., a, b, a, c
                m, a, b = aside, seq[-2], seq[-1]
            else:
                m, a, b = ahead, b, c
            mark(m)
            t0, t1, t2 = tris[m]
            seq.append(t0 if (t0 != a and t0 != b) else (t1 if (t1 != a and t1 != b) else t2))

    pieces = []
    # Start where the mesh is thinnest (fewest neighbours): the strips then
    # run along it instead of leaving lone triangles behind.
    order = sorted(range(len(tris)), key=deg.__getitem__)
    for k in order:
        if used[k]:
            continue
        mark(k)
        a, b, c = tris[k]
        # the rotation whose far edge has a free neighbour, so it grows
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            if take(y, z)[0] is not None:
                break
        seq = grow([x, y, z])
        seq.reverse()
        pieces.append(grow(seq))
    return pieces


def stripify(tris):
    """tris: [(a, b, c)] vertex ids. Returns the strip pieces, each a list
    of vertex ids: every 3 consecutive ids are a triangle of the list, or
    a turn's (a, b, a: no area). Triangles with a repeated id (no area) are
    left out. Each group of triangles joined by edges gets the shortest of
    three tries (no turns, turns where nothing is ahead, turns towards the
    thinner triangle): a regular grid does best without turns (1.05
    vertices a triangle against 1.17), the city's patches with them."""
    tris = [t for t in tris if t[0] != t[1] and t[1] != t[2] and t[0] != t[2]]
    if not tris:
        return []
    try:
        import native_accel
        res = native_accel.stripify(tris)
        if res is not None:
            return res
    except ImportError:
        pass
    pieces = []
    for group in _components(tris):
        adj = _build_adj(group)
        best = None
        for got in (stripify_plain(group, _adj=adj), _turning(group, False, _adj=adj), _turning(group, True, _adj=adj)):
            if best is None or sum(len(x) + 2 for x in got) < sum(len(x) + 2 for x in best):
                best = got
            if len(best) == 1 and len(best[0]) == len(group) + 2:
                break   # one piece, no turn: none shorter
        pieces += best
    return pieces


def stripify_plain(tris, _adj=None):
    """stripify without turns: every 3 consecutive ids of a piece are a
    triangle of the list (oriented reads them so)."""
    if _adj is None:
        tris = [t for t in tris if t[0] != t[1] and t[1] != t[2] and t[0] != t[2]]
        edges, adj, deg = _build_adj(tris)
    else:
        edges, adj, base_deg = _adj
        deg = base_deg.copy()
    used = bytearray(len(tris))

    def mark(m):
        used[m] = 1
        for nb in adj[m]:
            deg[nb] -= 1

    def take(a, b):
        """The unused triangle on edge a-b with the fewest free neighbours."""
        lst = edges.get((a, b) if a < b else (b, a))
        if not lst:
            return None
        best, score = None, 4
        for m in lst:
            if not used[m]:
                s = deg[m]
                if s < score:
                    best, score = m, s
        return best

    def grow(seq):
        while True:
            a, b = seq[-2], seq[-1]
            m = take(a, b)
            if m is None:
                return seq
            mark(m)
            t0, t1, t2 = tris[m]
            seq.append(t0 if (t0 != a and t0 != b) else (t1 if (t1 != a and t1 != b) else t2))

    pieces = []
    # Start where the mesh is thinnest (fewest neighbours): the strips then
    # run along it instead of leaving lone triangles behind.
    order = sorted(range(len(tris)), key=deg.__getitem__)
    for k in order:
        if used[k]:
            continue
        mark(k)
        a, b, c = tris[k]
        # the rotation whose far edge has a free neighbour, so it grows
        for x, y, z in ((a, b, c), (b, c, a), (c, a, b)):
            if take(y, z) is not None:
                break
        seq = grow([x, y, z])
        seq.reverse()
        pieces.append(grow(seq))
    return pieces


def in_order(tris):
    """Strip pieces drawing the triangles in their order: a piece goes on
    while the next triangle shares its last edge. Triangles with a repeated
    id (no area, no pixel) are left out."""
    tris = [t for t in tris if len(set(t)) == 3]
    pieces, cur = [], None
    for k, t in enumerate(tris):
        if cur and cur[-2] in t and cur[-1] in t:
            cur.append(next(v for v in t if v != cur[-2] and v != cur[-1]))
            continue
        # a new piece, turned so that its far edge is the next triangle's
        nxt = tris[k + 1] if k + 1 < len(tris) else ()
        a, b, c = t
        cur = next((list(r) for r in ((a, b, c), (b, c, a), (c, a, b)) if r[1] in nxt and r[2] in nxt), [a, b, c])
        pieces.append(cur)
    return pieces


def join(pieces):
    """One strip from the pieces: the last id of one and the first of the next
    repeated in between (+2 vertices a join)."""
    out = []
    for p in pieces:
        if out:
            out += [out[-1], p[0]]
        out += p
    return out


def _turn(t):
    """A triangle's ids from its smallest on, its winding kept."""
    k = t.index(min(t))
    return t[k:] + t[:k]


def wound(strip, k):
    """The strip's k-th triangle as the GE winds it: every other one turned."""
    a, b, c = strip[k:k + 3]
    return (a, b, c) if k % 2 == 0 else (b, a, c)


def oriented(tris):
    """Strip pieces for a batch drawn with culling: each triangle keeps its
    winding as the GE reads a strip (the odd ones turned). stripify's
    pieces, turns and all (a turn keeps the windings of a mesh wound one
    way), cut where one would turn a triangle over; a piece that starts
    turned starts on an odd place (its first id twice: a triangle with no
    area). Triangles with a repeated id are left out."""
    want = {}
    for t in tris:
        if len(set(t)) == 3:
            want[tuple(sorted(t))] = _turn(tuple(t))
    pieces = []

    def first(tri):
        return list(tri) if _turn(tri) == want[tuple(sorted(tri))] else [tri[0]] + list(tri)

    def close(cur):
        while len(cur) > 3 and len(set(cur[-3:])) < 3:   # a turn left hanging at the cut
            cur.pop()
        pieces.append(cur)
    for piece in stripify(tris):
        cur = None
        for k in range(len(piece) - 2):
            tri = tuple(piece[k:k + 3])
            if len(set(tri)) < 3:   # a turn's: no area, no winding
                if cur is not None:
                    cur.append(piece[k + 2])
                continue
            if cur is None:
                cur = first(tri)
                continue
            cur.append(piece[k + 2])
            if tuple(cur[-3:]) != tri or _turn(wound(cur, len(cur) - 3)) != want[tuple(sorted(tri))]:
                cur.pop()
                close(cur)
                cur = first(tri)
        if cur:
            close(cur)
    return pieces


def join_oriented(pieces):
    """join, each piece starting on an even place (its windings kept)."""
    out = []
    for p in pieces:
        if out:
            out += [out[-1], p[0]]
            if len(out) % 2:
                out.append(p[0])
        out += p
    return out


def check_oriented(tris, strips):
    """The strips together draw the triangles, each wound as given."""
    want = Counter(_turn(tuple(t)) for t in tris if len(set(t)) == 3)
    got = Counter(_turn(wound(st, k)) for st in strips for k in range(len(st) - 2) if len(set(st[k:k + 3])) == 3)
    if got != want:
        raise ValueError(f'oriented strip differs: {sum((want - got).values())} missing, {sum((got - want).values())} extra')


def triangles(strip):
    """The triangles of a strip with area (no repeated id), as sorted tuples."""
    return Counter(tuple(sorted(strip[k:k + 3])) for k in range(len(strip) - 2)
                   if len(set(strip[k:k + 3])) == 3)


def check(tris, strips):
    """The strips together draw exactly the list's triangles (as vertex sets)."""
    want = Counter(tuple(sorted(t)) for t in tris if len(set(t)) == 3)
    got = sum((triangles(st) for st in strips), Counter())
    if got != want:
        missing, extra = want - got, got - want
        raise ValueError(f'strip differs from its triangles: {sum(missing.values())} missing, {sum(extra.values())} extra')


if __name__ == '__main__':
    import random
    # a 40x40 grid of quads, shuffled, plus loose and degenerate triangles
    w = 40
    tris = []
    for y in range(w):
        for x in range(w):
            a, b, c, d = y * (w + 1) + x, y * (w + 1) + x + 1, (y + 1) * (w + 1) + x, (y + 1) * (w + 1) + x + 1
            tris += [(a, b, c), (b, d, c)]
    tris += [(5000, 5001, 5002), (6000, 6001, 6002), (7, 7, 8), (1, 2, 3), (1, 2, 3)]
    random.seed(1)
    random.shuffle(tris)
    for name, make in (('stripify', stripify), ('in_order', in_order)):
        strip = join(make(tris))
        check(tris, [strip])
        print(f'{name}: {len(tris)} triangles -> strip of {len(strip)} vertices ({len(strip) / len(tris):.2f} per triangle)')
    strip = join_oriented(oriented(tris))
    check_oriented(tris, [strip])
    print(f'oriented: {len(tris)} triangles -> strip of {len(strip)} vertices ({len(strip) / len(tris):.2f} per triangle)')
    ordered = [tuple(sorted(t)) for t in tris if len(set(t)) == 3]
    strip = join(in_order(tris))
    assert [k for k in (tuple(sorted(strip[i:i + 3])) for i in range(len(strip) - 2) if len(set(strip[i:i + 3])) == 3)] == ordered
