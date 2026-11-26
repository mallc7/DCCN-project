"""GRIDROUTE 2077 - Network Routing Algorithm Visualizer (SCCN project)
Run:  streamlit run app.py
"""
import base64, heapq, itertools, math, random, time
from collections import deque
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
import streamlit as st

st.set_page_config(page_title="GRIDROUTE 2077", page_icon="⚡", layout="wide")

INF = math.inf
C = dict(bg="#07060f", edge="#3b3470", cyan="#05d9e8", mag="#ff2a6d",
         yel="#f9f002", vio="#7a2cff", red="#ff3131", grn="#39ff14", panel="#120d2b")

# ───────────────────────── look & feel ─────────────────────────
def embedded_fonts():
    css, d = "", Path(__file__).parent / "fonts"
    kinds = {".ttf": ("font/ttf", "truetype"), ".otf": ("font/otf", "opentype"),
             ".woff": ("font/woff", "woff"), ".woff2": ("font/woff2", "woff2")}
    for f in sorted(d.glob("*")) if d.exists() else []:
        s = f.stem.lower().replace(" ", "").replace("-", "").replace("_", "")
        fam = "Cyber Horiz" if ("cyber" in s and "horiz" in s) else "Boldonse" if "boldonse" in s else None
        if fam and f.suffix.lower() in kinds:
            mime, fmt = kinds[f.suffix.lower()]
            b64 = base64.b64encode(f.read_bytes()).decode()
            css += f"@font-face{{font-family:'{fam}';src:url(data:{mime};base64,{b64}) format('{fmt}');}}"
    return css

CSS = """
@import url('https://fonts.googleapis.com/css2?family=Boldonse&family=Orbitron:wght@600;900&family=Rajdhani:wght@500;600;700&family=Share+Tech+Mono&display=swap');
%FONTS%
:root{--cy:#05d9e8;--mg:#ff2a6d;--ye:#f9f002;--vi:#7a2cff;--bg:#07060f;
 --title:'Cyber Horiz','Orbitron',sans-serif;--blk:'Boldonse','Orbitron',sans-serif;}
.stApp{background:radial-gradient(1100px 560px at 88% -8%,#3a0f6a66,transparent),
 radial-gradient(900px 500px at -8% 108%,#05d9e822,transparent),var(--bg);
 font-family:'Rajdhani',sans-serif;font-size:1.1rem;color:#d9d4ff}
.stApp::before{content:"";position:fixed;inset:0;pointer-events:none;z-index:0;
 background-image:linear-gradient(#05d9e80f 1px,transparent 1px),linear-gradient(90deg,#05d9e80f 1px,transparent 1px);
 background-size:44px 44px}
.stApp::after{content:"";position:fixed;inset:0;pointer-events:none;z-index:9999;
 background:repeating-linear-gradient(0deg,transparent 0 2px,#00000030 2px 3px)}
header[data-testid="stHeader"]{background:transparent}
[data-testid="stSidebar"]{background:#0b0817;border-right:1px solid #ff2a6d88;box-shadow:0 0 30px #ff2a6d22}
[data-testid="stSidebar"] label p,[data-testid="stWidgetLabel"] p{font-family:var(--title);letter-spacing:.06em;color:var(--cy)}
.hero{padding:.6rem 0 1.1rem}
.hero h1{font-family:var(--title);font-size:clamp(2.2rem,6.5vw,4.6rem);letter-spacing:.07em;line-height:1.05;margin:0;
 color:var(--cy);text-shadow:3px 0 var(--mg),-3px 0 #f9f002aa,0 0 26px #05d9e8aa;animation:glitch 1.2s steps(1) 1}
.hero .sub{font-family:var(--blk);font-size:.78rem;line-height:2.2;color:var(--mg);margin:.4rem 0 0;text-shadow:0 0 10px #ff2a6d99}
@keyframes glitch{0%{transform:translate(0)}12%{transform:translate(-6px,2px);clip-path:inset(10% 0 55% 0)}
 24%{transform:translate(7px,-3px);clip-path:inset(55% 0 8% 0)}36%{transform:translate(-3px,0);clip-path:none}
 48%{transform:translate(4px,1px);clip-path:inset(30% 0 30% 0)}60%,100%{transform:none;clip-path:none}}
h2,h3{font-family:var(--blk)!important;font-size:.95rem!important;line-height:2.2!important;color:var(--mg)!important;text-shadow:0 0 10px #ff2a6d77}
.stTabs [data-baseweb="tab-list"]{gap:.4rem;border-bottom:1px solid #05d9e844}
.stTabs [data-baseweb="tab"]{font-family:var(--title);font-size:1.05rem;letter-spacing:.08em;color:#9a94d6}
.stTabs [aria-selected="true"]{color:var(--ye);text-shadow:0 0 12px var(--ye)}
.stTabs [data-baseweb="tab-highlight"]{background:var(--mg);box-shadow:0 0 14px var(--mg)}
.stButton>button{font-family:var(--blk);font-size:.68rem;line-height:1.8;background:var(--panel);color:var(--cy);
 border:1px solid var(--cy);border-radius:0;padding:.85rem 1.3rem;transition:all .15s;
 clip-path:polygon(0 0,calc(100% - 12px) 0,100% 12px,100% 100%,12px 100%,0 calc(100% - 12px))}
.stButton>button:hover{background:var(--cy);color:var(--bg);box-shadow:0 0 20px var(--cy);border-color:var(--cy)}
.stButton>button:focus-visible{outline:2px solid var(--ye);outline-offset:2px}
[data-testid="stMetric"]{background:#0e0b1fcc;border-left:3px solid var(--mg);padding:.7rem 1rem;box-shadow:inset 0 0 24px #7a2cff22}
[data-testid="stMetricValue"]{font-family:var(--blk);font-size:1.15rem;color:var(--ye);text-shadow:0 0 10px #f9f00288}
[data-testid="stMetricLabel"] p{font-family:var(--title);letter-spacing:.06em}
code,pre,.stCode{font-family:'Share Tech Mono',monospace!important}
.note{border:1px solid #05d9e855;border-left:3px solid var(--cy);background:#0e0b1fcc;padding:.7rem 1rem;margin:.3rem 0 1rem}
.note b{font-family:var(--title);color:var(--ye);letter-spacing:.05em}
@media (prefers-reduced-motion:reduce){.hero h1{animation:none}}
"""
st.markdown(f"<style>{CSS.replace('%FONTS%', embedded_fonts())}</style>", unsafe_allow_html=True)

# ───────────────────────── network model ─────────────────────────
@st.cache_data
def build_network(n, extra, seed):
    rng = random.Random(seed)
    names = [f"R{i+1}" for i in range(n)]
    min_d, pos = 0.55 / math.sqrt(n), {}
    for r in names:
        for _ in range(300):
            p = (rng.random(), rng.random())
            if all(math.dist(p, q) >= min_d for q in pos.values()):
                break
        pos[r] = p
    full = nx.Graph()
    for a, b in itertools.combinations(names, 2):
        full.add_edge(a, b, d=math.dist(pos[a], pos[b]))
    tree = nx.minimum_spanning_tree(full, weight="d")          # guarantees connectivity
    pool = sorted((e for e in full.edges if not tree.has_edge(*e)), key=lambda e: full.edges[e]["d"])[:3 * extra + 3]
    G = nx.Graph(); G.add_nodes_from(names)
    for a, b in list(tree.edges) + rng.sample(pool, min(extra, len(pool))):
        G.add_edge(a, b, weight=max(2, round(full[a][b]["d"] * 60) + rng.randint(1, 8)))
    return G, pos

ekey = lambda e: tuple(sorted(e, key=lambda x: int(x[1:])))
elab = lambda e: " ⟷ ".join(ekey(e))
fmt = lambda x: "∞" if x == INF else (int(x) if float(x).is_integer() else round(x, 1))
pcost = lambda H, p: sum(H[a][b]["weight"] for a, b in zip(p, p[1:]))

def tree_paths(pred, s, nodes):
    out = {s: [s]}
    for n in nodes:
        if n == s: continue
        p = [n]
        while p[-1] in pred and p[-1] != s: p.append(pred[p[-1]])
        if p[-1] == s: out[n] = p[::-1]
    return out

# ───────────────────────── routing algorithms ─────────────────────────
# every algorithm returns: dist, paths{dest:[route]}, steps[{title,lines,visited,current}], ops, (extras)
def dijkstra(H, s, t, pos):
    dist = {n: INF for n in H}; dist[s] = 0; pred, done, steps, ops = {}, set(), [], 0
    pq = [(0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u in done: continue
        done.add(u); lines = []
        for v in sorted(H[u]):
            if v in done: continue
            w = H[u][v]["weight"]; nd = d + w; ops += 1
            if nd < dist[v]:
                lines.append(f"{u}→{v}: {fmt(d)}+{w} = {fmt(nd)} < {fmt(dist[v])}  ✔ update")
                dist[v], pred[v] = nd, u; heapq.heappush(pq, (nd, v))
            else:
                lines.append(f"{u}→{v}: {fmt(nd)} ≥ {fmt(dist[v])}  keep")
        steps.append(dict(title=f"Settle {u} at cost {fmt(d)}", lines=lines or ["no unsettled neighbours"], visited=set(done), current=u))
    return dict(dist=dist, paths=tree_paths(pred, s, H), steps=steps, ops=ops)

def bellman_ford(H, s, t, pos):
    dist = {n: INF for n in H}; dist[s] = 0; pred, steps, ops = {}, [], 0
    arcs = [(u, v, H[u][v]["weight"]) for u, v in H.edges] + [(v, u, H[u][v]["weight"]) for u, v in H.edges]
    for r in range(1, len(H)):
        ch = []
        for u, v, w in arcs:
            ops += 1
            if dist[u] + w < dist[v]:
                ch.append(f"{u}→{v}: {fmt(dist[u])}+{w} = {fmt(dist[u]+w)} (was {fmt(dist[v])})")
                dist[v], pred[v] = dist[u] + w, u
        steps.append(dict(title=f"Round {r}: relax all {len(arcs)} directed links", lines=ch or ["no change - converged"],
                          visited={n for n in dist if dist[n] < INF}, current=None))
        if not ch: break
    return dict(dist=dist, paths=tree_paths(pred, s, H), steps=steps, ops=ops)

def a_star(H, s, t, pos):
    eu = lambda a, b: math.dist(pos[a], pos[b])
    ratio = min(H[a][b]["weight"] / max(eu(a, b), 1e-9) for a, b in H.edges) if H.number_of_edges() else 1
    h = lambda n: ratio * eu(n, t)                              # admissible: never overestimates
    g, pred, closed, steps, ops = {s: 0}, {}, set(), [], 0
    pq = [(h(s), 0, s)]
    while pq:
        f, gc, u = heapq.heappop(pq)
        if u in closed: continue
        closed.add(u); lines = []
        if u != t:
            for v in sorted(H[u]):
                ops += 1; ng = gc + H[u][v]["weight"]
                if ng < g.get(v, INF):
                    g[v], pred[v] = ng, u; heapq.heappush(pq, (ng + h(v), ng, v))
                    lines.append(f"{u}→{v}: g={fmt(ng)}  h={h(v):.0f}  f={ng+h(v):.0f}  ✔ queue")
        else:
            lines.append("destination popped - shortest path is final")
        steps.append(dict(title=f"Expand {u}  g={fmt(gc)}  h={h(u):.0f}  f={f:.0f}", lines=lines or ["nothing new"], visited=set(closed), current=u))
        if u == t: break
    paths = tree_paths(pred, s, [t]) if t in g else {s: [s]}
    return dict(dist=g, paths=paths, steps=steps, ops=ops)

def floyd_warshall(H, s, t, pos):
    names = list(H); n = len(names); ix = {v: i for i, v in enumerate(names)}
    D = [[INF] * n for _ in range(n)]; N = [[None] * n for _ in range(n)]
    for i in range(n): D[i][i], N[i][i] = 0, i
    for u, v in H.edges:
        w = H[u][v]["weight"]; i, j = ix[u], ix[v]
        D[i][j] = D[j][i] = w; N[i][j], N[j][i] = j, i
    steps, ops = [], 0
    for k in range(n):
        lines, cnt = [], 0
        for i in range(n):
            for j in range(n):
                ops += 1
                if D[i][k] + D[k][j] < D[i][j]:
                    if cnt < 10: lines.append(f"{names[i]}→{names[j]}: {fmt(D[i][j])} ⟶ {fmt(D[i][k]+D[k][j])} via {names[k]}")
                    D[i][j] = D[i][k] + D[k][j]; N[i][j] = N[i][k]; cnt += 1
        if cnt > 10: lines.append(f"... and {cnt-10} more shortcuts")
        steps.append(dict(title=f"Allow {names[k]} as an intermediate router - {cnt} shortcuts", lines=lines or ["no shortcuts found"],
                          visited=set(names[:k + 1]), current=names[k]))
    paths = {}
    for v in names:
        if D[ix[s]][ix[v]] == INF: continue
        p, c = [s], ix[s]
        while c != ix[v]: c = N[c][ix[v]]; p.append(names[c])
        paths[v] = p
    return dict(dist={v: D[ix[s]][ix[v]] for v in names}, paths=paths, steps=steps, ops=ops,
                matrix=pd.DataFrame([[fmt(x) for x in r] for r in D], index=names, columns=names))

def distance_vector(H, s, t, pos):
    nodes = list(H)
    dist = {u: {d: INF for d in nodes} for u in nodes}; nh = {u: {d: None for d in nodes} for u in nodes}
    for u in nodes:
        dist[u][u], nh[u][u] = 0, u
        for v in H[u]: dist[u][v], nh[u][v] = H[u][v]["weight"], v
    steps = [dict(title="Round 0: every router knows only its direct neighbours", lines=[f"{u}: {', '.join(f'{v}={dist[u][v]}' for v in sorted(H[u])) or 'isolated'}" for u in nodes[:12]],
                  visited=set(), current=None)]
    ops, rounds = 0, 0
    for r in range(1, len(nodes) + 1):
        nd = {u: dict(dist[u]) for u in nodes}; nn = {u: dict(nh[u]) for u in nodes}; ch, who = [], set()
        for u in nodes:
            for v in H[u]:
                w = H[u][v]["weight"]
                for d in nodes:
                    ops += 1
                    if dist[v][d] + w < nd[u][d]:
                        ch.append(f"{u}: to {d} {fmt(nd[u][d])} → {fmt(dist[v][d]+w)} via {v}")
                        nd[u][d], nn[u][d] = dist[v][d] + w, v; who.add(u)
        dist, nh, rounds = nd, nn, r
        shown = ch[:14] + ([f"... and {len(ch)-14} more updates"] if len(ch) > 14 else [])
        steps.append(dict(title=f"Round {r}: routers swap vectors with neighbours", lines=shown or ["no table changed - converged"], visited=who, current=None))
        if not ch: break
    paths = {}
    for d in nodes:
        p, c = [s], s
        while c != d and nh[c][d] and len(p) <= len(nodes): c = nh[c][d]; p.append(c)
        if c == d: paths[d] = p
    return dict(dist=dist[s], paths=paths, steps=steps, ops=ops, rounds=rounds, dv=dict(dist=dist, nh=nh))

def bfs(H, s, t, pos):
    pred, seen, front, steps, ops, lvl = {}, {s}, [s], [], 0, 0
    steps.append(dict(title=f"Start at {s}", lines=["metric = hop count; link costs are ignored"], visited={s}, current=s))
    while front:
        lvl += 1; nxt, lines = [], []
        for u in front:
            for v in sorted(H[u]):
                ops += 1
                if v not in seen: seen.add(v); pred[v] = u; nxt.append(v); lines.append(f"{u}→{v}: reached in {lvl} hop{'s' if lvl>1 else ''}")
        if nxt: steps.append(dict(title=f"Hop {lvl}: discovered {', '.join(nxt)}", lines=lines, visited=set(seen), current=None))
        front = nxt
    return dict(dist={n: INF for n in H}, paths=tree_paths(pred, s, H), steps=steps, ops=ops)

def bidir_dijkstra(H, s, t, pos):
    df, db = {s: 0}, {t: 0}
    pf, pb = {}, {}
    done_f, done_b = set(), set()
    pq_f, pq_b = [(0, s)], [(0, t)]
    best, meet, steps, ops = INF, None, [], 0
    while pq_f and pq_b:
        while pq_f and pq_f[0][1] in done_f: heapq.heappop(pq_f)
        while pq_b and pq_b[0][1] in done_b: heapq.heappop(pq_b)
        if not pq_f or not pq_b: break
        if pq_f[0][0] + pq_b[0][0] >= best:
            steps.append(dict(title=f"Frontiers meet (bound {fmt(pq_f[0][0])}+{fmt(pq_b[0][0])} ≥ {fmt(best)})",
                              lines=[f"optimal cost {fmt(best)} via {meet}"], visited=done_f | done_b, current=meet))
            break
        if pq_f[0][0] <= pq_b[0][0]:
            d, u = heapq.heappop(pq_f); done_f.add(u); lines = []
            if u in db and d + db[u] < best:
                best, meet = d + db[u], u
                lines.append(f"★ meet at {u}: total {fmt(best)}")
            for v in sorted(H[u]):
                ops += 1; nd = d + H[u][v]["weight"]
                if nd < df.get(v, INF):
                    df[v], pf[v] = nd, u; heapq.heappush(pq_f, (nd, v))
                    lines.append(f"fwd {u}→{v}: {fmt(nd)}")
                if v in db and nd + db[v] < best:
                    best, meet = nd + db[v], v
                    lines.append(f"★ meet at {v}: total {fmt(best)}")
            steps.append(dict(title=f"Forward settle {u} (cost {fmt(d)})", lines=lines or ["no improvements"],
                              visited=done_f | done_b, current=u))
        else:
            d, u = heapq.heappop(pq_b); done_b.add(u); lines = []
            if u in df and df[u] + d < best:
                best, meet = df[u] + d, u
                lines.append(f"★ meet at {u}: total {fmt(best)}")
            for v in sorted(H[u]):
                ops += 1; nd = d + H[u][v]["weight"]
                if nd < db.get(v, INF):
                    db[v], pb[v] = nd, u; heapq.heappush(pq_b, (nd, v))
                    lines.append(f"bwd {u}→{v}: {fmt(nd)}")
                if v in df and df[v] + nd < best:
                    best, meet = df[v] + nd, v
                    lines.append(f"★ meet at {v}: total {fmt(best)}")
            steps.append(dict(title=f"Backward settle {u} (cost {fmt(d)})", lines=lines or ["no improvements"],
                              visited=done_f | done_b, current=u))
    paths = {s: [s]}
    if meet is not None:
        fwd = [meet]
        while fwd[-1] in pf and fwd[-1] != s: fwd.append(pf[fwd[-1]])
        bwd, c = [], meet
        while c in pb and c != t: c = pb[c]; bwd.append(c)
        if fwd[-1] == s and (meet == t or (bwd and bwd[-1] == t)):
            paths[t] = fwd[::-1] + bwd
    return dict(dist={t: best}, paths=paths, steps=steps, ops=ops)

def spfa(H, s, t, pos):
    dist = {n: INF for n in H}; dist[s] = 0
    pred, inq, q, steps, ops = {}, {s}, deque([s]), [], 0
    while q:
        u = q.popleft(); inq.discard(u); lines = []
        for v in sorted(H[u]):
            ops += 1; nd = dist[u] + H[u][v]["weight"]
            if nd < dist[v]:
                lines.append(f"{u}→{v}: {fmt(dist[v])} → {fmt(nd)}  ✔ relax")
                dist[v], pred[v] = nd, u
                if v not in inq: q.append(v); inq.add(v)
        steps.append(dict(title=f"Pop {u} (cost {fmt(dist[u])})", lines=lines or ["no neighbours improved"],
                          visited={n for n in dist if dist[n] < INF}, current=u))
    return dict(dist=dist, paths=tree_paths(pred, s, H), steps=steps, ops=ops)

def greedy_best_first(H, s, t, pos):
    h = lambda n: math.dist(pos[n], pos[t])
    pq, seen, pred, closed, steps, ops = [(h(s), s)], {s}, {}, set(), [], 0
    while pq:
        hv, u = heapq.heappop(pq); closed.add(u); lines = []
        if u == t:
            steps.append(dict(title=f"Reached {t}", lines=["destination popped (path may be suboptimal)"],
                              visited=set(closed), current=u))
            break
        for v in sorted(H[u]):
            ops += 1
            if v not in seen:
                seen.add(v); pred[v] = u; heapq.heappush(pq, (h(v), v))
                lines.append(f"{u}→{v}: straight-line h={h(v):.2f}  ✔ queue")
        steps.append(dict(title=f"Expand {u} (h={hv:.2f})", lines=lines or ["no unvisited neighbours"],
                          visited=set(closed), current=u))
    paths = tree_paths(pred, s, [t]) if (t in pred or t == s) else {s: [s]}
    return dict(dist={n: INF for n in H}, paths=paths, steps=steps, ops=ops)

def minimax_bottleneck(H, s, t, pos):
    bn = {n: INF for n in H}; bn[s] = 0
    pred, done, pq, steps, ops = {}, set(), [(0, s)], [], 0
    while pq:
        b, u = heapq.heappop(pq)
        if u in done: continue
        done.add(u); lines = []
        for v in sorted(H[u]):
            if v in done: continue
            ops += 1; nb = max(b, H[u][v]["weight"])
            if nb < bn[v]:
                lines.append(f"{u}→{v}: max({fmt(b)}, {H[u][v]['weight']}) = {fmt(nb)} < {fmt(bn[v])}  ✔ update")
                bn[v], pred[v] = nb, u; heapq.heappush(pq, (nb, v))
            else:
                lines.append(f"{u}→{v}: {fmt(nb)} ≥ {fmt(bn[v])}  keep")
        steps.append(dict(title=f"Settle {u} (bottleneck {fmt(b)})", lines=lines or ["no unsettled neighbours"],
                          visited=set(done), current=u))
    return dict(dist=bn, paths=tree_paths(pred, s, H), steps=steps, ops=ops)

ALGOS = {
    "Dijkstra": dict(fn=dijkstra, real="OSPF / IS-IS (link-state)", big="O((V+E) log V)",
        how="Grows a settled region outward from the source, always settling the cheapest unsettled router next. Each router floods its links, then runs this locally."),
    "Bidirectional Dijkstra": dict(fn=bidir_dijkstra, real="Large-scale path engines", big="O((V+E) log V) (~½ search)", single_pair=True,
        how="Runs Dijkstra simultaneously from both source and destination until the two settled frontiers meet, cutting the explored region roughly in half."),
    "Bellman-Ford": dict(fn=bellman_ford, real="Basis of RIP-style routing", big="O(V·E)",
        how="Relaxes every link in rounds. After k rounds every route of up to k hops is correct. Slower than Dijkstra but tolerates negative costs."),
    "SPFA (Queue BF)": dict(fn=spfa, real="Sparse-graph shortest paths", big="O(k·E) avg, O(V·E) worst",
        how="Shortest Path Faster Algorithm: an optimized Bellman-Ford that uses a queue to only re-relax neighbours of routers whose distance actually improved."),
    "A* search": dict(fn=a_star, real="Geo-routing, traffic engineering", big="O(E) best case", single_pair=True,
        how="Dijkstra plus a heuristic: straight-line distance to the target steers the search toward the destination and skips routers that point the wrong way."),
    "Greedy Best-First": dict(fn=greedy_best_first, real="Fast heuristic forwarding", big="O(E log V)", single_pair=True,
        how="Always jumps to the neighbour closest in straight-line distance to the destination, ignoring link costs. Very fast, but not guaranteed to find the cheapest route."),
    "Floyd-Warshall": dict(fn=floyd_warshall, real="Offline planning, all-pairs tables", big="O(V³)",
        how="Computes the best route between every pair of routers by allowing one more router at a time as an intermediate hop."),
    "Distance Vector": dict(fn=distance_vector, real="RIP, early ARPANET", big="O(rounds·V·E)",
        how="No router sees the map. Each one sends its whole table to its neighbours and updates with the Bellman-Ford equation until the tables stop changing."),
    "Minimax Bottleneck": dict(fn=minimax_bottleneck, real="QoS / congestion-aware routing", big="O((V+E) log V)",
        how="Minimizes the heaviest single link along the path (bottleneck cost) instead of total sum cost — useful for avoiding congested or high-latency links."),
    "BFS (min hops)": dict(fn=bfs, real="Hop-count metrics", big="O(V+E)",
        how="Explores in layers of equal hop count. Finds the fewest routers, not the cheapest links, so it can lose to the other algorithms on cost."),
}

def run(algo, H, s, t, pos):
    t0 = time.perf_counter(); r = ALGOS[algo]["fn"](H, s, t, pos)
    r["us"] = (time.perf_counter() - t0) * 1e6
    return r

def routing_table(algo, H, s, pos):
    paths = {}
    if ALGOS[algo].get("single_pair"):
        for d in H:
            if d != s: paths.update(run(algo, H, s, d, pos)["paths"] if d in H else {})
    else:
        paths = run(algo, H, s, None, pos)["paths"]
    rows = []
    for d in H:
        if d == s: continue
        p = paths.get(d)
        rows.append({"Destination": d, "Next hop": p[1] if p else "-", "Cost": pcost(H, p) if p else "∞",
                     "Hops": len(p) - 1 if p else "-", "Full path": " → ".join(p) if p else "unreachable"})
    return pd.DataFrame(rows)

# ───────────────────────── drawing ─────────────────────────
def draw(G, pos, down, path=None, seen=(), cur=None, src=None, dst=None, pkt=None, ghost=None, weights=True):
    fig, ax = plt.subplots(figsize=(8.6, 6)); fig.patch.set_facecolor(C["bg"]); ax.set_facecolor(C["bg"])
    live = [e for e in G.edges if frozenset(e) not in down]; dead = [e for e in G.edges if frozenset(e) in down]
    nx.draw_networkx_edges(G, pos, edgelist=live, edge_color=C["edge"], width=1.6, ax=ax)
    nx.draw_networkx_edges(G, pos, edgelist=dead, edge_color=C["red"], width=1.6, style="dashed", ax=ax)
    for a, b in dead:
        ax.text((pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2, "✖", color=C["red"], fontsize=15, ha="center", va="center", zorder=6,
                bbox=dict(boxstyle="round,pad=.15", fc=C["bg"], ec="none"))
    if ghost and len(ghost) > 1:
        nx.draw_networkx_edges(G, pos, edgelist=list(zip(ghost, ghost[1:])), edge_color=C["mag"], width=2, style="dotted", alpha=.55, ax=ax)
    if path and len(path) > 1:
        pe = list(zip(path, path[1:]))
        for lw, al in [(18, .08), (10, .2), (3.4, 1)]:
            nx.draw_networkx_edges(G, pos, edgelist=pe, edge_color=C["yel"], width=lw, alpha=al, ax=ax)
    if weights:
        for a, b in live:
            ax.text((pos[a][0] + pos[b][0]) / 2, (pos[a][1] + pos[b][1]) / 2, str(G[a][b]["weight"]), color=C["cyan"], fontsize=8,
                    ha="center", va="center", zorder=4, bbox=dict(boxstyle="round,pad=.12", fc=C["bg"], ec="none"))
    for n, (x, y) in pos.items():
        col = C["grn"] if n == src else C["mag"] if n == dst else C["yel"] if n == cur else C["cyan"] if n in seen else C["vio"]
        ax.scatter([x], [y], s=1500, c=col, alpha=.10, zorder=2); ax.scatter([x], [y], s=720, c=col, alpha=.22, zorder=2)
        ax.scatter([x], [y], s=430, c=C["panel"], edgecolors=col, linewidths=2.2, zorder=3)
        ax.text(x, y, n, color="white", fontsize=8.5, fontweight="bold", ha="center", va="center", zorder=5)
    if pkt:
        ax.scatter([pkt[0]], [pkt[1]], s=2400, c=C["mag"], alpha=.18, zorder=7); ax.scatter([pkt[0]], [pkt[1]], s=800, c=C["mag"], alpha=.4, zorder=7)
        ax.scatter([pkt[0]], [pkt[1]], s=130, c="white", zorder=8)
    ax.set_xlim(-.08, 1.08); ax.set_ylim(-.08, 1.08); ax.axis("off"); fig.tight_layout(pad=0)
    return fig

def show(slot, fig):
    slot.pyplot(fig); plt.close(fig)

# ───────────────────────── sidebar ─────────────────────────
st.markdown('<div class="hero"><h1>GRIDROUTE 2077</h1><p class="sub">Network routing algorithm visualizer</p></div>', unsafe_allow_html=True)
st.session_state.setdefault("seed", 2077)
with st.sidebar:
    st.markdown("### Control deck")
    algo = st.selectbox("Routing algorithm", list(ALGOS))
    n = st.slider("Routers", 6, 16, 10)
    extra = st.slider("Redundant links", 1, 20, 7)
    st.number_input("Topology seed", 0, 99999, key="seed")
    st.button("⟳ New topology", on_click=lambda: st.session_state.update(seed=random.randint(0, 99999)))
    G, pos = build_network(n, extra, st.session_state.seed)
    sig = f"{n}_{extra}_{st.session_state.seed}"
    names = list(G)
    src = st.selectbox("Source router", names, index=0, key=f"s{sig}")
    dst = st.selectbox("Destination router", names, index=n - 1, key=f"d{sig}")
    links = sorted(G.edges, key=lambda e: [int(x[1:]) for x in ekey(e)])
    cut = st.multiselect("Cut links (static failure)", [elab(e) for e in links], key=f"c{sig}")
    weights = st.toggle("Show link costs", True)

down = {frozenset(l.split(" ⟷ ")) for l in cut}
H = G.copy(); H.remove_edges_from([tuple(d) for d in down])
if src == dst:
    st.warning("Pick two different routers in the control deck."); st.stop()
main = run(algo, H, src, dst, pos)
route = main["paths"].get(dst)
info = ALGOS[algo]

tabs = st.tabs(["Network", "Algorithm lab", "Routing tables", "Link failure", "Algorithm arena"])

# ── Network ──
with tabs[0]:
    c1, c2 = st.columns([3, 2])
    with c1:
        show(st.empty(), draw(G, pos, down, path=route, src=src, dst=dst, weights=weights))
    with c2:
        st.markdown(f'<div class="note"><b>{algo}</b><br>{info["how"]}<br><br>Used in: {info["real"]}<br>Complexity: {info["big"]}</div>', unsafe_allow_html=True)
        m1, m2 = st.columns(2)
        m1.metric("Path cost", pcost(H, route) if route else "∞"); m2.metric("Hops", len(route) - 1 if route else "-")
        st.code(" → ".join(route) if route else f"{dst} is unreachable from {src}", language=None)
        st.metric("Links up", f"{H.number_of_edges()} / {G.number_of_edges()}")
        if not nx.is_connected(H): st.warning(f"Network is split into {nx.number_connected_components(H)} islands.")
        with st.expander("Link table"):
            st.dataframe(pd.DataFrame([{"Link": elab(e), "Cost": G[e[0]][e[1]]["weight"], "State": "DOWN" if frozenset(e) in down else "up"} for e in links]), hide_index=True, width="stretch")

# ── Algorithm lab ──
with tabs[1]:
    st.markdown(f"### {algo} step by step")
    steps = main["steps"]
    cA, cB = st.columns([5, 1])
    step = cA.slider("Step", 0, len(steps), len(steps), key=f"step_{algo}_{sig}_{src}_{dst}")
    play = cB.button("▶ Play")
    g_slot, l_slot = st.columns([3, 2]); g_slot, l_slot = g_slot.empty(), l_slot.empty()
    def frame(i):
        st_ = steps[i - 1] if i else None
        done = i == len(steps)
        show(g_slot, draw(G, pos, down, path=route if done else None, seen=st_["visited"] if st_ else (), cur=st_["current"] if st_ else None,
                          src=src, dst=dst, weights=weights))
        l_slot.code(("Initial state - nothing explored yet." if not st_ else st_["title"] + "\n" + "─" * 34 + "\n" + "\n".join(st_["lines"]))
                    + (f"\n\nDone. Route: {' → '.join(route)}  cost {pcost(H, route)}" if done and route else ""), language=None)
    if play:
        for i in range(len(steps) + 1): frame(i); time.sleep(.7)
    else:
        frame(step)
    if "matrix" in main:
        with st.expander("All-pairs cost matrix"): st.dataframe(main["matrix"], width="stretch")
    if "dv" in main:
        with st.expander("Converged routing tables"):
            r_ = st.selectbox("Router", names, key=f"dvr{sig}")
            st.dataframe(pd.DataFrame([{"Destination": d, "Cost": fmt(main["dv"]["dist"][r_][d]), "Next hop": main["dv"]["nh"][r_][d] or "-"} for d in names if d != r_]), hide_index=True, width="stretch")

# ── Routing tables ──
with tabs[2]:
    st.markdown("### Forwarding table")
    rt = st.selectbox("Router", names, index=names.index(src), key=f"rt{sig}")
    st.markdown(f'<div class="note"><b>{rt}</b> keeps only the next hop for each destination. Each packet is forwarded one hop at a time, using the algorithm <b>{algo}</b>.</div>', unsafe_allow_html=True)
    st.dataframe(routing_table(algo, H, rt, pos), hide_index=True, width="stretch")

# ── Link failure ──
with tabs[3]:
    st.markdown("### Sever a link mid-flight")
    if not route or len(route) < 2:
        st.info("No route between these routers right now.")
    else:
        on_path = list(zip(route, route[1:]))
        choice = st.selectbox("Link to cut while the packet travels", [elab(e) for e in on_path], index=len(on_path) // 2, key="sev_" + "".join(route))
        go = st.button("⚡ Launch packet")
        f_slot, log_slot = st.empty(), st.empty()
        i = [elab(e) for e in on_path].index(choice); a, b = on_path[i]
        H1 = H.copy(); H1.remove_edge(a, b); down1 = down | {frozenset((a, b))}
        if not go:
            show(f_slot, draw(G, pos, down, path=route, src=src, dst=dst, weights=weights))
            log_slot.code("Ready. Press Launch packet.", language=None)
        else:
            log = []
            def say(m): log.append(m); log_slot.code("\n".join(log), language=None)
            def glide(u, v, p, dn, gh=None):
                for k in range(1, 5):
                    xy = (pos[u][0] + (pos[v][0] - pos[u][0]) * k / 4, pos[u][1] + (pos[v][1] - pos[u][1]) * k / 4)
                    show(f_slot, draw(G, pos, dn, path=p, src=src, dst=dst, pkt=xy, ghost=gh, weights=weights)); time.sleep(.03)
            say(f"{src} → {dst} using {algo}. Route: {' → '.join(route)}  (cost {pcost(H, route)})")
            for u, v in zip(route[:i + 1], route[1:i + 1]):
                say(f"  {u} forwards to {v}"); glide(u, v, route, down)
            at = route[i]
            say(f"[!] Link {a} ⟷ {b} is DOWN. {at} can no longer forward the packet.")
            show(f_slot, draw(G, pos, down1, src=src, dst=dst, pkt=pos[at], ghost=route, weights=weights)); time.sleep(.8)
            res = run(algo, H1, at, dst, pos); Q = res["paths"].get(dst)
            say(f"  Distance vector re-converged in {res['rounds']} rounds." if algo == "Distance Vector"
                else f"  {algo} re-run from {at}: {res['ops']} operations.")
            if not Q:
                say("[x] No alternate path. Network partitioned - packet dropped.")
                show(f_slot, draw(G, pos, down1, src=src, dst=dst, pkt=pos[at], ghost=route, weights=weights))
                st.error(f"{dst} is unreachable once {a} ⟷ {b} fails.")
            else:
                say(f"  New route from {at}: {' → '.join(Q)}  (cost {pcost(H1, Q)})")
                for u, v in zip(Q, Q[1:]):
                    say(f"  {u} forwards to {v}"); glide(u, v, Q, down1, route)
                say(f"[ok] Delivered to {dst}.")
                show(f_slot, draw(G, pos, down1, path=Q, src=src, dst=dst, ghost=route, weights=weights))
                m = st.columns(3); done_cost = pcost(H, route[:i + 1])
                m[0].metric("Planned cost", pcost(H, route)); m[1].metric("Detour from failure", pcost(H1, Q)); m[2].metric("Total travelled", done_cost + pcost(H1, Q))

# ── Arena ──
with tabs[4]:
    st.markdown("### All algorithms, same route")
    rows = []
    for name in ALGOS:
        r = run(name, H, src, dst, pos); p = r["paths"].get(dst)
        rows.append({"Algorithm": name, "Path": " → ".join(p) if p else "unreachable", "Cost": pcost(H, p) if p else INF,
                     "Hops": len(p) - 1 if p else None, "Operations": r["ops"], "Time (µs)": round(r["us"])})
    df = pd.DataFrame(rows); best = df["Cost"].min()
    df["Optimal cost"] = ["yes" if c == best else "no" for c in df["Cost"]]
    df["Cost"] = df["Cost"].map(fmt)
    st.dataframe(df, hide_index=True, width="stretch")
    st.bar_chart(df.set_index("Algorithm")["Operations"], color="#05d9e8")
    st.markdown('<div class="note"><b>Reading this</b><br>Dijkstra, Bidirectional Dijkstra, Bellman-Ford, SPFA, A*, Floyd-Warshall and Distance Vector agree on optimal total cost. '
                'BFS minimises hops, Greedy Best-First follows straight-line proximity, and Minimax Bottleneck minimises the heaviest single link, so they can pick costlier total paths.</div>', unsafe_allow_html=True)
