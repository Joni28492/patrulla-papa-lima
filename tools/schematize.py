"""Simplify the street network: keep the main / named streets and redraw them with
horizontal and vertical segments only (a tidy RPG-style grid that keeps the topology)."""
import math
from collections import defaultdict

MAIN = {'trunk', 'primary', 'secondary', 'tertiary'}
MINOR = {'residential', 'unclassified', 'living_street'}
MIN_NAMED_LEN = 260      # px (130 m): shorter named minor streets are dropped
ANG = math.radians(36)   # below this a segment is treated as horizontal / vertical
SPREAD = 70              # px: max shift allowed when straightening a chain
SNAP = 16                # px grid (8 m): merges near-parallel carriageways, removes tiny jogs
RDP_EPS = 22


def rdp(pts, eps):
    if len(pts) < 3: return pts
    (x0, y0), (x1, y1) = pts[0], pts[-1]; dx, dy = x1 - x0, y1 - y0; L = math.hypot(dx, dy) or 1e-9
    dmax, imax = -1, 0
    for i in range(1, len(pts) - 1):
        d = abs(dy * (pts[i][0] - x0) - dx * (pts[i][1] - y0)) / L
        if d > dmax: dmax, imax = d, i
    if dmax > eps: return rdp(pts[:imax + 1], eps)[:-1] + rdp(pts[imax:], eps)
    return [pts[0], pts[-1]]


def plen(p): return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(p, p[1:]))


class UF:
    def __init__(s, n, vals):
        s.p = list(range(n)); s.lo = list(vals); s.hi = list(vals); s.sum = list(vals); s.n = [1] * n
    def f(s, a):
        while s.p[a] != a: s.p[a] = s.p[s.p[a]]; a = s.p[a]
        return a
    def u(s, a, b, spread):
        a, b = s.f(a), s.f(b)
        if a == b: return True
        lo, hi = min(s.lo[a], s.lo[b]), max(s.hi[a], s.hi[b])
        if hi - lo > spread: return False
        s.p[b] = a; s.lo[a], s.hi[a] = lo, hi; s.sum[a] += s.sum[b]; s.n[a] += s.n[b]; return True
    def val(s, a): a = s.f(a); return s.sum[a] / s.n[a]


def schematize(roads):
    """roads: list of (wpx, highway, tags, pts). Returns the simplified list (same tuple format)."""
    named_len = defaultdict(float)
    for wpx, h, t, pts in roads:
        if t.get('name'): named_len[t['name']] += plen(pts)
    keep = []
    for r in roads:
        wpx, h, t, pts = r; nm = t.get('name')
        if h in MAIN: keep.append(r)
        elif h in MINOR and nm and named_len[nm] >= MIN_NAMED_LEN: keep.append(r)
        elif h == 'pedestrian' and nm and named_len[nm] >= 60: keep.append(r)
    # join ways that simply continue each other (same street, nothing else meeting there)
    key0 = lambda p: (round(p[0], 2), round(p[1], 2))
    keep = [list(r) for r in keep]
    for r in keep: r[3] = list(r[3])
    changed = True
    while changed:
        changed = False
        inner = defaultdict(int); ends = defaultdict(list)
        for i, r in enumerate(keep):
            if r is None: continue
            p = r[3]
            for q in p[1:-1]: inner[key0(q)] += 1
            ends[key0(p[0])].append((i, 0)); ends[key0(p[-1])].append((i, 1))
        for k, lst in ends.items():
            if len(lst) != 2 or inner[k] or lst[0][0] == lst[1][0]: continue
            (i, ei), (j, ej) = lst; a_, b_ = keep[i], keep[j]
            if a_ is None or b_ is None or a_[2].get('name') != b_[2].get('name') or a_[1] != b_[1]: continue
            if (a_[2].get('oneway') in ('yes', '1', '-1')) != (b_[2].get('oneway') in ('yes', '1', '-1')): continue
            pa = a_[3] if ei == 1 else a_[3][::-1]; pb = b_[3] if ej == 0 else b_[3][::-1]
            if a_[2].get('oneway') in ('yes', '1', '-1') and (ei == 0 or ej == 1): continue   # keep travel direction consistent
            a_[3] = pa + pb[1:]; keep[j] = None; changed = True; break
    keep = [tuple(r) for r in keep if r is not None]
    # junctions = points shared by several kept ways (or way ends)
    key = lambda p: (round(p[0], 2), round(p[1], 2))
    cnt = defaultdict(int)
    for _, _, _, pts in keep:
        for i, p in enumerate(pts): cnt[key(p)] += 1 if 0 < i < len(pts) - 1 else 2
    nid = {}; pos = []
    def node(p, shared):
        k = key(p) if shared else ('u', len(pos))
        if k not in nid: nid[k] = len(pos); pos.append((p[0], p[1]))
        return nid[k]
    edges = []   # (road index, [node ids])
    for ri, (wpx, h, t, pts) in enumerate(keep):
        cut = [i for i, p in enumerate(pts) if i == 0 or i == len(pts) - 1 or cnt[key(p)] >= 2]
        for a, b in zip(cut, cut[1:]):
            seg = rdp(pts[a:b + 1], RDP_EPS)
            ids = [node(seg[0], True)] + [node(q, False) for q in seg[1:-1]] + [node(seg[-1], True)]
            edges.append((ri, ids, pts[a:b + 1]))
    # a diagonal street between two junctions keeps no intermediate bends -> a single clean turn
    def isdiag(a, b):
        (x0, y0), (x1, y1) = pos[a], pos[b]; g = math.atan2(abs(y1 - y0), abs(x1 - x0)); return ANG <= g <= math.pi / 2 - ANG
    def dirn(a, b): (x0, y0), (x1, y1) = pos[a], pos[b]; return math.atan2(y1 - y0, x1 - x0)
    for e in edges:
        ids = e[1]; ch = True
        while ch and len(ids) > 2:
            ch = False
            for i in range(1, len(ids) - 1):
                a, v, b = ids[i - 1], ids[i], ids[i + 1]
                d1, d2 = dirn(a, v), dirn(v, b); turn = abs((d2 - d1 + math.pi) % (2 * math.pi) - math.pi)
                if turn < math.radians(35) and (isdiag(a, v) or isdiag(v, b)) and isdiag(a, b):
                    del ids[i]; ch = True; break
    n = len(pos)
    ux = UF(n, [p[0] for p in pos]); uy = UF(n, [p[1] for p in pos])
    segs = []
    for ri, ids, _ in edges:
        for a, b in zip(ids, ids[1:]):
            if a == b: continue
            (x0, y0), (x1, y1) = pos[a], pos[b]; L = math.hypot(x1 - x0, y1 - y0)
            ang = math.atan2(abs(y1 - y0), abs(x1 - x0))
            segs.append((L, a, b, ang))
    segs.sort(key=lambda s: -s[0])
    for L, a, b, ang in segs:            # longest first: big avenues get straightened first
        if ang < ANG: uy.u(a, b, SPREAD)
        elif ang > math.pi / 2 - ANG: ux.u(a, b, SPREAD)
    S = lambda v: round(v / SNAP) * SNAP
    npos = [(S(ux.val(i)), S(uy.val(i))) for i in range(n)]
    out = []
    for ri, ids, orig in edges:
        wpx, h, t, _ = keep[ri]
        P = [npos[ids[0]]]
        for a, b in zip(ids, ids[1:]):
            (x0, y0), (x1, y1) = P[-1], npos[b]
            if (x0, y0) == (x1, y1): continue
            if x0 != x1 and y0 != y1:   # diagonal: one right-angle turn, on the side of the original street
                ma, mb = pos[a], pos[b]; mx, my = (ma[0] + mb[0]) / 2, (ma[1] + mb[1]) / 2
                om = min(orig, key=lambda q: (q[0] - mx) ** 2 + (q[1] - my) ** 2)
                c1, c2 = (x1, y0), (x0, y1)
                P.append(c1 if (c1[0] - om[0]) ** 2 + (c1[1] - om[1]) ** 2 <= (c2[0] - om[0]) ** 2 + (c2[1] - om[1]) ** 2 else c2)
            P.append((x1, y1))
        # drop collinear points
        Q = [P[0]]
        for p in P[1:]:
            if len(Q) >= 2 and ((Q[-2][0] == Q[-1][0] == p[0]) or (Q[-2][1] == Q[-1][1] == p[1])): Q[-1] = p
            elif p != Q[-1]: Q.append(p)
        if len(Q) > 1: out.append((wpx, h, t, Q))
    # prune short dead-end stubs (repeat a few times)
    for _ in range(3):
        deg = defaultdict(int)
        for _, _, _, Q in out: deg[Q[0]] += 1; deg[Q[-1]] += 1
        out = [r for r in out if not (plen(r[3]) < 70 and (deg[r[3][0]] == 1 or deg[r[3][-1]] == 1))]
    # remove exact duplicates created by merging parallel carriageways
    seen = set(); res = []
    for r in sorted(out, key=lambda r: -r[0]):
        k = tuple(sorted([r[3][0], r[3][-1]])) + (len(r[3]),)
        if k in seen and r[2].get('oneway') in ('yes', '1', '-1'): continue
        seen.add(k); res.append(r)
    return res
