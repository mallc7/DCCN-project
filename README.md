# GRIDROUTE 2077 - Network Routing Algorithm Visualizer

Python · NetworkX · Streamlit · Matplotlib

```
pip install -r requirements.txt
streamlit run app.py
```

**Fonts:** put `Cyber Horiz` (and optionally `Boldonse`) font files in `fonts/`. They are embedded automatically.
Boldonse also loads from Google Fonts (needs internet). Without Cyber Horiz the titles fall back to Orbitron.

## Features
- Random connected network of routers (MST backbone + redundant links, costs from link length)
- Pick the algorithm: Dijkstra, Bellman-Ford, A*, Floyd-Warshall, Distance Vector, BFS
- Algorithm lab: step slider + autoplay with the relaxation log for each step
- Routing tables: next hop, cost and path from any router
- Link failure: packet animates along the route, a link is cut mid-flight, the router recomputes and reroutes
- Static link cuts from the sidebar, partition detection
- Arena: all algorithms compared on cost, operations and time

## Concepts covered
Routing tables, shortest paths, link-state vs distance-vector routing, convergence, heuristics, fault tolerance.
