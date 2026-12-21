"""
Established P2P Protocol Baselines for Head-to-Head Comparison with SCOPE v2
=============================================================================
All baselines use the exact same message/byte constants as ScopeV2Config:
  - hdr_query_bytes = 64 B
  - ack_bytes       = 24 B
  - hdr_ctrl_bytes  = 32 B
  - entry_gossip_b  = 14 B

Protocols implemented:
  1. Gnutella-Flood (TTL = 3, 5) — duplicate-suppressing BFS flooding over unstructured overlay
  2. k-Walker Random Walk (k = 1, 4, TTL = 20) — Lv et al. (2002)
  3. GIA-style Overlay — capacity-weighted neighbor adaptation + 1-hop index replication
     + degree-biased random walk (Chawathe et al., 2003)
  4. Chord-style Structured DHT — ring + m-bit finger tables with churn stabilization
     overhead & successor fallback under failures (Stoica et al., 2001)
  5. Barabasi-Albert + Greedy — non-strategic scale-free preferential attachment baseline
"""

import bisect
import math
import random
from collections import deque
from typing import Dict, List, Optional, Set, Tuple

import networkx as nx
import numpy as np

HDR_Q = 64
ACK_B = 24
HDR_C = 32
ENTRY_B = 14


def eval_gnutella_flood(G: nx.Graph, ttl: int = 3, num_queries: int = 200,
                        malicious: Optional[Set[int]] = None, seed: int = 42) -> Dict[str, float]:
    mal = malicious or set()
    rng = random.Random(seed + 101)
    nodes = [u for u in G.nodes() if u not in mal]
    if len(nodes) < 2:
        return {"ssr_pct": 0.0, "avg_hops": 0.0, "msgs_per_query": 0.0, "bytes_per_query": 0.0}
    succ = 0
    tot_hops = 0
    tot_msgs = 0
    for _ in range(num_queries):
        src, tgt = rng.sample(nodes, 2)
        seen = {src}
        q = deque([(src, 0)])
        msgs = 0
        found_h = None
        while q:
            u, d = q.popleft()
            if d >= ttl:
                continue
            if u in mal and u != src:
                continue
            for v in G.neighbors(u):
                msgs += 1
                if v == tgt:
                    if found_h is None or d + 1 < found_h:
                        found_h = d + 1
                if v not in seen:
                    seen.add(v)
                    q.append((v, d + 1))
        if found_h is not None:
            succ += 1
            tot_hops += found_h
        tot_msgs += msgs
    return {
        "ssr_pct": round(100.0 * succ / num_queries, 2),
        "avg_hops": round(tot_hops / succ, 3) if succ else 0.0,
        "msgs_per_query": round(tot_msgs / num_queries, 2),
        "bytes_per_query": round(tot_msgs * HDR_Q / num_queries + (ACK_B * succ / num_queries), 1),
        "ctrl_bytes_per_node_iter": round(2.0 * (sum(dict(G.degree()).values()) / max(1, len(G))) * HDR_C / 5.0, 1),
    }


def eval_k_random_walk(G: nx.Graph, k_walkers: int = 1, ttl: int = 20, num_queries: int = 200,
                       malicious: Optional[Set[int]] = None, seed: int = 42) -> Dict[str, float]:
    mal = malicious or set()
    rng = random.Random(seed + 202)
    nodes = [u for u in G.nodes() if u not in mal]
    if len(nodes) < 2:
        return {"ssr_pct": 0.0, "avg_hops": 0.0, "msgs_per_query": 0.0, "bytes_per_query": 0.0}
    succ = 0
    tot_hops = 0
    tot_msgs = 0
    for _ in range(num_queries):
        src, tgt = rng.sample(nodes, 2)
        nbrs = list(G.neighbors(src))
        if not nbrs:
            continue
        found_h = None
        msgs = 0
        # Launch k parallel walkers with TTL split per Lv et al. (2002)
        per_ttl = ttl
        for wi in range(k_walkers):
            curr = src
            prev = None
            for step in range(1, per_ttl + 1):
                if curr in mal and curr != src:
                    break
                cur_n = list(G.neighbors(curr))
                if not cur_n:
                    break
                cand = [v for v in cur_n if v != prev] or cur_n
                nxt = rng.choice(cand)
                msgs += 1
                prev = curr
                curr = nxt
                if curr == tgt:
                    if found_h is None or step < found_h:
                        found_h = step
                    break
        if found_h is not None:
            succ += 1
            tot_hops += found_h
        tot_msgs += msgs
    return {
        "ssr_pct": round(100.0 * succ / num_queries, 2),
        "avg_hops": round(tot_hops / succ, 3) if succ else 0.0,
        "msgs_per_query": round(tot_msgs / num_queries, 2),
        "bytes_per_query": round(tot_msgs * HDR_Q / num_queries + (ACK_B * succ / num_queries), 1),
        "ctrl_bytes_per_node_iter": round(HDR_C * 2.0, 1),
    }


def build_gia_overlay(num_nodes: int = 500, avg_deg: int = 4, seed: int = 42) -> Tuple[nx.Graph, Dict[int, float], float]:
    """
    Build a GIA-style capacity-adapted unstructured overlay (Chawathe et al., 2003):
      - Heterogeneous peer capacities (Zipf/heavy-tailed proxy matching P2P measurements)
      - Peers drop low-capacity neighbors and attach to high-capacity peers within max degree
      - 1-hop index replication (each peer caches direct neighbors' content lists)
    Returns (G, capacities, ctrl_bytes_per_node_iter).
    """
    rng = random.Random(seed + 303)
    np_rng = np.random.default_rng(seed + 303)
    p = min(1.0, avg_deg / max(1, num_nodes))
    G = nx.erdos_renyi_graph(n=num_nodes, p=p, seed=seed)
    if not nx.is_connected(G):
        comps = [list(c) for c in nx.connected_components(G)]
        for i in range(len(comps) - 1):
            G.add_edge(rng.choice(comps[i]), rng.choice(comps[i + 1]))

    # Capacity distribution mimicking GIA (heterogeneous: most low, ~10% high)
    caps = {}
    for u in G.nodes():
        r = np_rng.random()
        if r < 0.08:
            caps[u] = float(np_rng.uniform(20.0, 32.0))
        elif r < 0.30:
            caps[u] = float(np_rng.uniform(8.0, 16.0))
        else:
            caps[u] = float(np_rng.uniform(2.0, 6.0))

    # GIA topology adaptation rounds (20 passes)
    ctrl_b = 0
    for _ in range(20):
        nodes = list(G.nodes())
        rng.shuffle(nodes)
        for u in nodes[: max(1, num_nodes // 5)]:
            nbrs = list(G.neighbors(u))
            if not nbrs:
                continue
            worst = min(nbrs, key=lambda v: caps[v] / max(1, G.degree(v)))
            cand = rng.choice(nodes)
            if cand != u and not G.has_edge(u, cand) and G.degree(cand) < int(caps[cand]) + 4:
                ctrl_b += 2 * HDR_C
                if (caps[cand] / max(1, G.degree(cand))) > (caps[worst] / max(1, G.degree(worst))) * 1.15:
                    if G.degree(worst) > 1:
                        G.remove_edge(u, worst)
                        G.add_edge(u, cand)
    # Plus 1-hop replication index sync cost per iteration
    avg_d = sum(dict(G.degree()).values()) / max(1, num_nodes)
    ctrl_b_per_node_iter = (ctrl_b / max(1, num_nodes * 20)) + (avg_d * (HDR_C + ENTRY_B * avg_d) * 0.2)
    return G, caps, round(ctrl_b_per_node_iter, 1)


def eval_gia_search(G: nx.Graph, caps: Dict[int, float], ttl: int = 20, num_queries: int = 200,
                    malicious: Optional[Set[int]] = None, seed: int = 42) -> Dict[str, float]:
    """GIA search: 1-hop neighbor index check + degree/capacity-biased random walk."""
    mal = malicious or set()
    rng = random.Random(seed + 404)
    nodes = [u for u in G.nodes() if u not in mal]
    if len(nodes) < 2:
        return {"ssr_pct": 0.0, "avg_hops": 0.0, "msgs_per_query": 0.0, "bytes_per_query": 0.0}
    succ = 0
    tot_hops = 0
    tot_msgs = 0
    for _ in range(num_queries):
        src, tgt = rng.sample(nodes, 2)
        curr = src
        seen = {src}
        found = False
        hops = 0
        msgs = 0
        for _ in range(ttl):
            if curr in mal and curr != src:
                break
            if G.has_edge(curr, tgt):
                hops += 1; msgs += 1; found = True; break
            # Check 1-hop replication table (direct neighbor knows its neighbors)
            bridge = next((n for n in G.neighbors(curr) if G.has_edge(n, tgt)), None)
            if bridge is not None:
                hops += 1; msgs += 1
                if bridge not in mal:
                    hops += 1; msgs += 1; found = True
                break
            # Biased random walk toward highest capacity/degree unvisited neighbor
            nbrs = list(G.neighbors(curr))
            if not nbrs:
                break
            unvisited = [n for n in nbrs if n not in seen]
            if unvisited:
                nxt = max(unvisited, key=lambda n: caps.get(n, 1.0) * max(1, G.degree(n)))
            else:
                weights = [caps.get(n, 1.0) * max(1, G.degree(n)) for n in nbrs]
                nxt = rng.choices(nbrs, weights=weights, k=1)[0]
            seen.add(nxt)
            hops += 1; msgs += 1
            curr = nxt
            if curr == tgt:
                found = True; break
        if found:
            succ += 1
            tot_hops += hops
        tot_msgs += msgs
    return {
        "ssr_pct": round(100.0 * succ / num_queries, 2),
        "avg_hops": round(tot_hops / succ, 3) if succ else 0.0,
        "msgs_per_query": round(tot_msgs / num_queries, 2),
        "bytes_per_query": round(tot_msgs * HDR_Q / num_queries + (ACK_B * succ / num_queries), 1),
    }


def eval_ba_greedy(num_nodes: int = 500, m: int = 2, ttl: int = 20, num_queries: int = 200,
                   seed: int = 42, G_override: Optional[nx.Graph] = None,
                   malicious: Optional[Set[int]] = None) -> Dict[str, float]:
    G = G_override if G_override is not None else nx.barabasi_albert_graph(num_nodes, m, seed=seed)
    mal = malicious or set()
    rng = random.Random(seed + 505)
    nodes = [u for u in G.nodes() if u not in mal]
    if len(nodes) < 2:
        return {"ssr_pct": 0.0, "avg_hops": 0.0, "msgs_per_query": 0.0, "bytes_per_query": 0.0}
    succ = 0
    tot_hops = 0
    tot_msgs = 0
    for _ in range(num_queries):
        src, tgt = rng.sample(nodes, 2)
        curr = src
        visited = {src}
        found = False
        hops = 0
        msgs = 0
        for _ in range(ttl):
            if curr in mal and curr != src:
                break
            if G.has_edge(curr, tgt):
                hops += 1; msgs += 1; found = True; break
            valid = [n for n in G.neighbors(curr) if n not in visited]
            if not valid:
                break
            nxt = max(valid, key=lambda n: G.degree(n))
            visited.add(nxt); hops += 1; msgs += 1; curr = nxt
            if curr == tgt:
                found = True; break
        if found:
            succ += 1; tot_hops += hops
        tot_msgs += msgs
    return {
        "ssr_pct": round(100.0 * succ / num_queries, 2),
        "avg_hops": round(tot_hops / succ, 3) if succ else 0.0,
        "msgs_per_query": round(tot_msgs / num_queries, 2),
        "bytes_per_query": round(tot_msgs * HDR_Q / num_queries + (ACK_B * succ / num_queries), 1),
        "ctrl_bytes_per_node_iter": 0.0,
    }


class ChordDHT:
    """
    Faithful Chord-style DHT simulation (Stoica et al., 2001):
      - m-bit identifier ring (m = 16 -> 65536 slots)
      - Finger table of size ceil(log2(N)) pointing to successor((id + 2^i) mod 2^m)
      - Explicit stabilization / fix_fingers control overhead per iteration
      - Accurate routing failure when dead/malicious fingers are stale (before stabilize!)
    """
    def __init__(self, num_nodes: int = 500, seed: int = 42, m_bits: int = 16):
        self.rng = random.Random(seed + 606)
        self.m = m_bits
        self.ring_sz = 1 << m_bits
        ids = sorted(self.rng.sample(range(self.ring_sz), num_nodes))
        self.ids = ids
        self.alive: Set[int] = set(ids)
        self.fingers: Dict[int, List[int]] = {}
        self.succ_list: Dict[int, List[int]] = {}
        self.rebuild_fingers()

    def _find_succ(self, target_id: int, sorted_ids: List[int]) -> int:
        idx = bisect.bisect_left(sorted_ids, target_id)
        if idx >= len(sorted_ids):
            return sorted_ids[0]
        return sorted_ids[idx]

    def rebuild_fingers(self):
        s_ids = sorted(self.alive)
        if not s_ids:
            return
        k_f = max(1, int(math.ceil(math.log2(max(2, len(s_ids))))))
        for idx, nid in enumerate(s_ids):
            fl = []
            for i in range(k_f):
                step = 1 << (self.m - k_f + i) if i < k_f else 1
                # Standard Chord spans power-of-2 distances up to half the ring
                dist = 1 << i if k_f == self.m else int(self.ring_sz * (2 ** i) / (2 ** k_f))
                fl.append(self._find_succ((nid + max(1, dist)) % self.ring_sz, s_ids))
            self.fingers[nid] = fl
            # Successor list of length r = 4 for basic fault resilience
            self.succ_list[nid] = [s_ids[(idx + j) % len(s_ids)] for j in range(1, min(5, len(s_ids)))]

    def to_graph(self) -> nx.Graph:
        G = nx.Graph()
        for u in self.alive:
            G.add_node(u)
        for u in self.alive:
            for v in set(self.fingers.get(u, [])) | set(self.succ_list.get(u, [])[:1]):
                if v in self.alive and v != u:
                    G.add_edge(u, v)
        return G

    def ctrl_bytes_per_node_iter(self, churn_rate: float = 0.0) -> float:
        """
        Chord stabilize + notify + fix_fingers (one finger refresh/step + 4-successor check)
        plus join/leave finger rebuild burst under churn.
        """
        n = max(1, len(self.alive))
        k_f = max(1, int(math.ceil(math.log2(max(2, n)))))
        # Periodic stabilize (2 msgs) + successor list sync (4 entries) + fix_fingers (avg log N/2 lookup * 2)
        base_b = (2 * HDR_C) + (HDR_C + 4 * ENTRY_B) + (k_f * HDR_C)
        # Churn-triggered finger stabilization burst: O(log^2 N) messages per join/leave
        churn_b = churn_rate * (k_f * k_f * HDR_C)
        return round(base_b + churn_b, 1)

    def _dist_cw(self, a: int, b: int) -> int:
        return (b - a) % self.ring_sz

    def eval_search(self, ttl: int = 20, num_queries: int = 200,
                    dead: Optional[Set[int]] = None, malicious: Optional[Set[int]] = None,
                    seed: int = 42) -> Dict[str, float]:
        dead_s = dead or set()
        mal_s = malicious or set()
        rng = random.Random(seed + 707)
        live_honest = [u for u in self.alive if u not in dead_s and u not in mal_s]
        if len(live_honest) < 2:
            return {"ssr_pct": 0.0, "avg_hops": 0.0, "msgs_per_query": 0.0, "bytes_per_query": 0.0}
        succ = 0
        tot_hops = 0
        tot_msgs = 0
        for _ in range(num_queries):
            src, tgt = rng.sample(live_honest, 2)
            curr = src
            found = False
            hops = 0
            msgs = 0
            visited = {src}
            for _ in range(ttl):
                if curr == tgt:
                    found = True; break
                if curr in mal_s and curr != src:
                    break
                # Pick closest preceding live finger to tgt
                d_cur = self._dist_cw(curr, tgt)
                cands = [f for f in self.fingers.get(curr, []) if f != curr and f not in visited]
                # Try live successor list too
                succs = [s for s in self.succ_list.get(curr, []) if s not in visited]
                best = None
                best_d = d_cur
                for f in cands + succs:
                    if f == tgt:
                        best = f; best_d = 0; break
                    df = self._dist_cw(f, tgt)
                    if df < best_d:
                        # If finger points to a dead node, timeout consumes 1 failed msg
                        if f in dead_s:
                            msgs += 1
                            continue
                        best_d = df
                        best = f
                if best is None:
                    # Try any live successor
                    alt = next((s for s in succs if s not in dead_s), None)
                    if alt is None:
                        break
                    best = alt
                visited.add(best)
                hops += 1; msgs += 1
                curr = best
                if curr == tgt:
                    found = True; break
            if found:
                succ += 1; tot_hops += hops
            tot_msgs += msgs
        return {
            "ssr_pct": round(100.0 * succ / num_queries, 2),
            "avg_hops": round(tot_hops / succ, 3) if succ else 0.0,
            "msgs_per_query": round(tot_msgs / num_queries, 2),
            "bytes_per_query": round(tot_msgs * HDR_Q / num_queries + (ACK_B * succ / num_queries), 1),
        }
