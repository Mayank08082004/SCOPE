"""
SCOPE v2 — Oracle-Free Bilateral Strategic Overlay Engine
=========================================================
Addresses every foundational flaw identified in v1:
  1. Strictly local 1-hop egocentric betweenness centrality (Everett & Borgatti, 2005)
     computed purely from neighbor adjacency lists exchanged during gossip — zero global oracle.
  2. Bilateral link admission with convex maintenance cost c(k) = (beta / (2*k0)) * k^2,
     enforcing the exact concave fixed-point degree ceiling k_max^* strictly by construction.
  3. Minimum-degree guard for non-blacklisted peers (eliminates the ~40% honest-node
     stranding defect of unilateral v1 drops).
  4. Actual per-edge packet forwarding simulation with real upload-capacity budgets and
     direct Beta-EWMA delivery estimation T_hat_{ij} (zero `is_defector` oracle flags).
  5. Multiplicative Proof-of-Throughput gating + neighbor-list degree cross-checking
     + hearsay-immune quarantine (defeats naive liars, droppers, sleepers, and limits Sybils).
  6. Progressive zero-flooding routing:
       - 'greedy'     : legacy single-path degree ascent (with 2-hop memory)
       - 'bt_1hop'    : greedy + backtracking + 1-hop neighbor content index
       - 'core_bloom' : bt_1hop + compact Bloom-filter directory synced among core hubs only
  7. Exact message and byte accounting for control plane and query plane overhead.
"""

import math
import random
import hashlib
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Set, Tuple

import networkx as nx
import numpy as np


# =====================================================================
# Parameters & Exact Fixed-Point Degree Ceiling
# =====================================================================
@dataclass
class ScopeV2Config:
    num_nodes: int = 500
    initial_degree: int = 4
    iterations: int = 60
    rewiring_prob: float = 0.20

    # Utility weights (calibrated so exact convex-cost fixed point k_max^* = 49)
    alpha: float = 2.0
    beta: float = 2.0
    gamma: float = 1.0
    bw_weight: float = 0.5      # omega_B
    k0: int = 10                # hub qualification threshold & cost scale
    eta: float = 2.0            # multiplicative throughput gating exponent (0 = ungated)
    hysteresis_eps: float = 0.10
    hysteresis_floor: float = 0.01

    # Local memory & safety
    memory_cap: int = 100
    sample_candidates: int = 12
    k_min_honest: int = 1       # honest peers are not stranded at degree 0

    # Proof-of-Throughput & quarantine (direct observation only; optimistic prior avoids cold-start trap)
    eps_t: float = 0.001
    prior_a: float = 3.0
    prior_b: float = 0.1
    ewma_decay: float = 0.70
    min_obs_quarantine: int = 3
    quarantine_thresh: float = 0.45
    enable_degree_crosscheck: bool = True
    enable_quarantine: bool = True
    enable_lie_detection: bool = True
    enable_bilateral: bool = True
    enable_min_degree_guard: bool = True
    use_ego_bc: bool = True
    use_global_bc: bool = False  # only True for ego-vs-global comparison baseline

    # Logistic Differential Service & forwarding workload
    bw_max_mbps: float = 100.0
    bw_min_mbps: float = 1.0
    bw_steepness: float = 0.5
    round_duration_s: float = 1.0      # 1.0 s forwarding epoch per OODA iteration
    packet_size_bytes: int = 8192      # 8 KB data/probe chunk (65.5 kbit)
    pkts_per_iter_mult: float = 4.0    # offered workload = mult * N forwarding flows/iter
    enable_workload_congestion: bool = True

    # Routing & Bloom directory
    ttl: int = 20
    max_backtracks: int = 12
    bloom_fp_rate: float = 0.01

    # Control-plane message size constants (bytes)
    hdr_ctrl_bytes: int = 32
    entry_gossip_bytes: int = 14       # 8B nodeID + 2B deg + 4B ego-BC float
    hdr_query_bytes: int = 64
    ack_bytes: int = 24
    backtrack_bytes: int = 48

    # Attackers
    attacker_type: Optional[str] = None  # None | naive_liar | intermittent_dropper | colluding_sybil | sleeper
    defector_ratio: float = 0.0
    sleeper_step: int = 10
    sleeper_deg: int = 10
    dropper_prob: float = 0.50
    sybil_drop_prob: float = 0.70

    seed: int = 42


def exact_degree_ceiling(alpha: float, beta: float, gamma: float, bw_weight: float, k0: int = 10) -> int:
    """
    Unconditional unique integer degree ceiling k_max^* of the bilateral convex-cost admission rule:
        Delta U_c^adm(u) = t_hat^eta * alpha * [ln(k_c + 2) + omega_B * B_u^ego] + gamma * t_hat * S_{cu}
                           - (beta / k0) * (k_c + 0.5)
    Since t_hat <= 1, B_u^ego <= 1, and S_{cu} <= 1 (independent of u's advertised degree!),
        Delta U_c^adm(u) <= alpha * [ln(k_c + 2) + omega_B] + gamma - (beta / k0) * (k_c + 0.5).
    Returns the smallest integer k_max^* >= 1 where this upper bound is <= 0.
    Even an adversary advertising deg = infinity cannot push an honest peer above k_max^*.
    """
    if beta <= 0:
        return 10**9
    k = 1
    while k < 10000:
        b_max = alpha * (math.log(k + 2.0) + bw_weight) + gamma
        dc = (beta / k0) * (k + 0.5)
        if dc >= b_max:
            return k
        k += 1
    return k


def logistic_bandwidth_mbps(deg: int, cfg: ScopeV2Config) -> float:
    val = cfg.bw_min_mbps + (cfg.bw_max_mbps - cfg.bw_min_mbps) / (
        1.0 + math.exp(-cfg.bw_steepness * (deg - cfg.k0))
    )
    return val


# =====================================================================
# Compact Bloom Filter (for Core-Hub Summary Directory)
# =====================================================================
class CompactBloom:
    """Lightweight Bloom filter using double-hashing (SHA/blake2b derived ints)."""
    __slots__ = ("m", "k", "bits")

    def __init__(self, expected_items: int, fp_rate: float = 0.01):
        n = max(1, expected_items)
        p = max(1e-5, min(0.5, fp_rate))
        m = max(16, int(math.ceil(-n * math.log(p) / (math.log(2.0) ** 2))))
        k = max(1, min(8, int(round((m / n) * math.log(2.0)))))
        self.m = m
        self.k = k
        self.bits = bytearray((m + 7) // 8)

    def _hashes(self, item: int):
        h1 = (item * 2654435761) & 0xFFFFFFFF
        h2 = ((item * 2246822519) ^ (item >> 13) ^ 0x9E3779B9) & 0xFFFFFFFF
        if h2 == 0:
            h2 = 1
        m = self.m
        for i in range(self.k):
            yield (h1 + i * h2) % m

    def add(self, item: int):
        for pos in self._hashes(item):
            self.bits[pos >> 3] |= (1 << (pos & 7))

    def __contains__(self, item: int) -> bool:
        bits = self.bits
        for pos in self._hashes(item):
            if not (bits[pos >> 3] & (1 << (pos & 7))):
                return False
        return True

    @property
    def nbytes(self) -> int:
        return len(self.bits)


# =====================================================================
# Strictly Local 1-Hop Egocentric Betweenness Centrality
# =====================================================================
def compute_ego_betweenness(G: nx.Graph, u: int) -> float:
    """
    Exact Everett & Borgatti (2005) 1-hop egocentric betweenness centrality of node u,
    normalized to [0, 1] by C(k_u, 2).
    Requires ONLY u's neighbor list and mutual edges among u's neighbors (1-hop gossip).
    """
    nbrs = list(G.neighbors(u))
    k = len(nbrs)
    if k < 2:
        return 0.0
    nbr_set = set(nbrs)
    adj_local = {v: set(G.neighbors(v)) & nbr_set for v in nbrs}
    total = 0.0
    for i in range(k):
        v = nbrs[i]
        av = adj_local[v]
        for j in range(i + 1, k):
            w = nbrs[j]
            if w not in av:
                # Number of shortest paths of length 2 between v and w in ego graph G_u^(1):
                # u itself provides 1 path, plus any common neighbor inside N_u.
                shared = len(av & adj_local[w])
                total += 1.0 / (1.0 + shared)
    max_pairs = 0.5 * k * (k - 1)
    return total / max_pairs if max_pairs > 0 else 0.0


def spearman_rank_corr(xs: List[float], ys: List[float]) -> float:
    """Compute Spearman rank correlation using pure NumPy (average tie ranks)."""
    if len(xs) < 3:
        return 0.0
    a = np.asarray(xs, dtype=np.float64)
    b = np.asarray(ys, dtype=np.float64)
    if np.std(a) < 1e-12 or np.std(b) < 1e-12:
        return 0.0

    def rankdata(arr):
        order = np.argsort(arr, kind="mergesort")
        ranks = np.empty_like(order, dtype=np.float64)
        sorted_arr = arr[order]
        n = len(arr)
        i = 0
        while i < n:
            j = i
            while j + 1 < n and sorted_arr[j + 1] == sorted_arr[i]:
                j += 1
            avg_r = 0.5 * (i + j) + 1.0
            ranks[order[i:j + 1]] = avg_r
            i = j + 1
        return ranks

    ra, rb = rankdata(a), rankdata(b)
    return float(np.corrcoef(ra, rb)[0, 1])


# =====================================================================
# Graph Initialization
# =====================================================================
def init_connected_er(num_nodes: int, initial_degree: int, seed: int) -> nx.Graph:
    rng = random.Random(seed)
    p = min(1.0, initial_degree / max(1, num_nodes))
    G = nx.erdos_renyi_graph(n=num_nodes, p=p, seed=seed)
    if not nx.is_connected(G):
        comps = [list(c) for c in nx.connected_components(G)]
        for idx in range(len(comps) - 1):
            G.add_edge(rng.choice(comps[idx]), rng.choice(comps[idx + 1]))
    return G


# =====================================================================
# SCOPE v2 Simulation Environment (Oracle-Free!)
# =====================================================================
class ScopeV2Simulator:
    def __init__(self, cfg: ScopeV2Config):
        self.cfg = cfg
        self.rng = random.Random(cfg.seed)
        np.random.seed(cfg.seed)
        random.seed(cfg.seed)

        self.G = init_connected_er(cfg.num_nodes, cfg.initial_degree, cfg.seed)
        self.k_cap = exact_degree_ceiling(cfg.alpha, cfg.beta, cfg.gamma, cfg.bw_weight, cfg.k0)

        # Assign malicious roles (PRIVATE ground truth — NEVER read by peer utility/routing!)
        nodes = list(self.G.nodes())
        self.malicious: Set[int] = set()
        self.sleeper_active: Set[int] = set()
        if cfg.attacker_type and cfg.defector_ratio > 0:
            n_def = int(len(nodes) * cfg.defector_ratio)
            self.malicious = set(self.rng.sample(nodes, n_def))
            if cfg.attacker_type == "colluding_sybil":
                syb_list = sorted(self.malicious)
                for i in range(len(syb_list)):
                    for j in range(i + 1, min(i + 4, len(syb_list))):
                        if not self.G.has_edge(syb_list[i], syb_list[j]):
                            self.G.add_edge(syb_list[i], syb_list[j])

        # Per-peer strictly local state
        self.memory: Dict[int, Set[int]] = {u: set(self.G.neighbors(u)) for u in nodes}
        self.ego_bc: Dict[int, float] = {u: compute_ego_betweenness(self.G, u) for u in nodes}
        self.global_bc: Dict[int, float] = {}
        self.obs_neighbors: Dict[int, Dict[int, Set[int]]] = {u: {} for u in nodes}
        self.obs_deg_adv: Dict[int, Dict[int, int]] = {u: {} for u in nodes}
        self.obs_bc_adv: Dict[int, Dict[int, float]] = {u: {} for u in nodes}

        # Per-directed-edge Beta-EWMA reputation (strictly direct ACK observations!)
        self.rep_a: Dict[Tuple[int, int], float] = {}
        self.rep_b: Dict[Tuple[int, int], float] = {}
        self.rep_obs: Dict[Tuple[int, int], int] = {}
        self.blacklist: Dict[int, Set[int]] = {u: set() for u in nodes}

        # Throughput accounting (last round & cumulative)
        self.round_bytes_acked: Dict[int, int] = {u: 0 for u in nodes}
        self.round_pkts_offered: int = 0
        self.round_pkts_delivered: int = 0
        self.round_pkts_dropped_mal: int = 0
        self.round_pkts_dropped_cong: int = 0
        self.throughput_history: List[Dict[str, float]] = []

        # Control-plane overhead counters (cumulative)
        self.ctrl_msgs: int = 0
        self.ctrl_bytes: int = 0
        self.gossip_bytes: int = 0
        self.swap_bytes: int = 0
        self.bloom_bytes: int = 0

        # Convergence & diagnostics
        self.step: int = 0
        self.swaps_per_iter: List[int] = []
        self.rejections_per_iter: List[int] = []
        self.quarantines_per_iter: List[int] = []
        self.max_deg_history: List[int] = []
        self.honest_iso_history: List[int] = []
        self.def_honest_deg_history: List[float] = []
        self.bc_spearman_history: List[Tuple[int, float]] = []
        self.isolation_step: Optional[int] = None

    # ---- Attacker Private Behavior ----
    def _is_actively_malicious(self, u: int) -> bool:
        if u not in self.malicious:
            return False
        if self.cfg.attacker_type == "sleeper":
            return u in self.sleeper_active
        return True

    def _advertised_degree(self, target: int, observer: int) -> int:
        actual = self.G.degree(target) if self.G.has_node(target) else 0
        if target not in self.malicious:
            return actual
        atype = self.cfg.attacker_type
        if atype == "naive_liar":
            return actual * 3 + 5
        if atype == "intermittent_dropper":
            return actual
        if atype == "colluding_sybil":
            return actual * 3 + 5
        if atype == "sleeper":
            return (actual * 3 + 5) if target in self.sleeper_active else actual
        return actual

    def _will_forward(self, node: int, prev_hop: int) -> bool:
        if node not in self.malicious:
            return True
        atype = self.cfg.attacker_type
        if atype == "naive_liar":
            return False
        if atype == "intermittent_dropper":
            return self.rng.random() >= self.cfg.dropper_prob
        if atype == "colluding_sybil":
            if prev_hop in self.malicious:
                return True
            return self.rng.random() >= self.cfg.sybil_drop_prob
        if atype == "sleeper":
            if node in self.sleeper_active:
                return False
            return True
        return True

    # ---- Direct Empirical Reputation ----
    def get_t_hat(self, observer: int, target: int) -> float:
        # Colluding Sybils falsely assign T=1.0 to fellow Sybils inside their OWN decisions
        if (
            self.cfg.attacker_type == "colluding_sybil"
            and observer in self.malicious
            and target in self.malicious
        ):
            return 1.0
        key = (observer, target)
        if key not in self.rep_a:
            return self.cfg.prior_a / (self.cfg.prior_a + self.cfg.prior_b)
        a = self.rep_a[key]
        b = self.rep_b[key]
        return max(self.cfg.eps_t, min(1.0, a / (a + b)))

    def _record_delivery(self, observer: int, target: int, acked: bool, nbytes: int):
        key = (observer, target)
        d = self.cfg.ewma_decay
        a = self.rep_a.get(key, self.cfg.prior_a) * d
        b = self.rep_b.get(key, self.cfg.prior_b) * d
        if acked:
            a += 1.0
            self.round_bytes_acked[target] = self.round_bytes_acked.get(target, 0) + nbytes
        else:
            b += 1.0
        self.rep_a[key] = a
        self.rep_b[key] = b
        obs = self.rep_obs.get(key, 0) + 1
        self.rep_obs[key] = obs

        # Quarantine check (strictly direct observation, never oracle!)
        if (
            self.cfg.enable_quarantine
            and observer not in self.malicious
            and obs >= self.cfg.min_obs_quarantine
            and (a / (a + b)) < self.cfg.quarantine_thresh
        ):
            self.blacklist[observer].add(target)

    # ---- Local Gossip & Degree Cross-Check ----
    def _observe_peer(self, u: int):
        if not self.G.has_node(u):
            return
        nbrs = list(self.G.neighbors(u))
        mem = self.memory[u]
        mem.update(nbrs)

        # Exchange neighbor list + ego-BC with each active neighbor (accounting bytes!)
        g_bytes = 0
        new_disc: Set[int] = set()
        for n in nbrs:
            n_nbrs = list(self.G.neighbors(n))
            n_set = set(n_nbrs)
            self.obs_neighbors[u][n] = n_set
            adv_n = self._advertised_degree(n, u)
            self.obs_deg_adv[u][n] = adv_n
            self.obs_bc_adv[u][n] = self.ego_bc.get(n, 0.0)
            # Degree-consistency check: honest churn drift is small; 3k+5 inflation exceeds 2*k+2
            if self.cfg.enable_lie_detection and u not in self.malicious and adv_n > 2 * len(n_set) + 2:
                self.blacklist[u].add(n)
            new_disc.update(n_nbrs)
            g_bytes += self.cfg.hdr_ctrl_bytes + self.cfg.entry_gossip_bytes * len(n_nbrs)
            self.ctrl_msgs += 1
            for cand in n_nbrs:
                if cand != u and cand not in self.obs_deg_adv[u]:
                    self.obs_deg_adv[u][cand] = self._advertised_degree(cand, u)
                    self.obs_bc_adv[u][cand] = self.ego_bc.get(cand, 0.0)
        self.gossip_bytes += g_bytes
        self.ctrl_bytes += g_bytes

        new_disc.discard(u)
        if len(new_disc) > self.cfg.memory_cap:
            new_disc = set(self.rng.sample(list(new_disc), self.cfg.memory_cap))
        mem.update(new_disc)
        # Keep memory bounded
        if len(mem) > self.cfg.memory_cap:
            # Prefer retaining active neighbors + recent discoveries
            extras = list(mem - set(nbrs))
            keep_n = max(0, self.cfg.memory_cap - len(nbrs))
            mem = set(nbrs) | set(self.rng.sample(extras, min(len(extras), keep_n)))
            self.memory[u] = mem

        # Check sleeper activation
        if self.cfg.attacker_type == "sleeper" and u in self.malicious and u not in self.sleeper_active:
            if self.step >= self.cfg.sleeper_step and self.G.degree(u) >= self.cfg.sleeper_deg:
                self.sleeper_active.add(u)

    def _effective_degree(self, observer: int, target: int) -> int:
        adv = self.obs_deg_adv[observer].get(target, self._advertised_degree(target, observer))
        if self.cfg.enable_degree_crosscheck:
            if target in self.obs_neighbors[observer]:
                return min(adv, len(self.obs_neighbors[observer][target]))
            if self.G.has_node(target) and self.G.has_edge(observer, target):
                return min(adv, self.G.degree(target))
        return adv

    def _handshake_verify(self, observer: int, cand: int) -> bool:
        """During SWAP_REQ handshake, observer retrieves cand's neighbor list to verify degree."""
        if not self.G.has_node(cand):
            return False
        if not self.cfg.enable_degree_crosscheck and not self.cfg.enable_lie_detection:
            return True
        c_nbrs = set(self.G.neighbors(cand))
        self.obs_neighbors[observer][cand] = c_nbrs
        adv = self._advertised_degree(cand, observer)
        self.obs_deg_adv[observer][cand] = adv
        self.ctrl_bytes += self.cfg.entry_gossip_bytes * len(c_nbrs)
        if self.cfg.enable_lie_detection and observer not in self.malicious and adv > 2 * len(c_nbrs) + 2:
            self.blacklist[observer].add(cand)
            return False
        return True

    def _target_bc(self, observer: int, target: int) -> float:
        if self.cfg.use_global_bc:
            return self.global_bc.get(target, 0.0)
        if not self.cfg.use_ego_bc:
            return 0.0
        return self.ego_bc.get(target, 0.0)

    # ---- Utility Function & Bilateral Admission ----
    def _benefit_term(self, u: int, v: int) -> float:
        """Non-cost utility benefit peer u derives from linking to peer v."""
        cfg = self.cfg
        deg_v = self._effective_degree(u, v)
        bc_v = self._target_bc(u, v)
        nu = set(self.G.neighbors(u))
        nv = self.obs_neighbors[u].get(v) if v in self.obs_neighbors[u] else set(self.G.neighbors(v))
        union_sz = len(nu | nv)
        s_uv = (len(nu & nv) / union_sz) if union_sz > 0 else 0.0
        t_hat = self.get_t_hat(u, v)
        if cfg.eta > 0:
            gate = t_hat ** cfg.eta
            return gate * cfg.alpha * (math.log(1.0 + deg_v) + cfg.bw_weight * bc_v) + cfg.gamma * t_hat * s_uv
        else:
            # Legacy v1-style additive comparison
            return cfg.alpha * (math.log(1.0 + deg_v) + cfg.bw_weight * bc_v) + cfg.gamma * s_uv + 0.3 * t_hat

    def utility(self, u: int, v: int) -> float:
        if not self.G.has_node(u) or not self.G.has_node(v):
            return -1e6
        k_u = self.G.degree(u)
        marginal_cost = (self.cfg.beta / self.cfg.k0) * max(0.0, k_u - 0.5)
        return self._benefit_term(u, v) - marginal_cost

    def _admission_gain(self, cand: int, requester: int) -> float:
        """
        Bilateral admission marginal utility for peer `cand` accepting an extra link from `requester`.
        Matches the exact symmetric-potential node marginal term F(k_c+1)-F(k_c) = alpha*ln(k_c+2)
        minus convex cost (beta/k0)*(k_c+0.5), gated by direct throughput reputation t_hat_{cand,req}^eta.
        """
        cfg = self.cfg
        k_c = self.G.degree(cand)
        bc_r = self._target_bc(cand, requester)
        nc = set(self.G.neighbors(cand))
        nr = self.obs_neighbors[cand].get(requester) if requester in self.obs_neighbors[cand] else set(self.G.neighbors(requester))
        union_sz = len(nc | nr)
        s_cr = (len(nc & nr) / union_sz) if union_sz > 0 else 0.0
        t_hat = self.get_t_hat(cand, requester)
        if cfg.eta > 0:
            gate = t_hat ** cfg.eta
            benefit = gate * cfg.alpha * (math.log(k_c + 2.0) + cfg.bw_weight * bc_r) + cfg.gamma * t_hat * s_cr
        else:
            benefit = cfg.alpha * (math.log(k_c + 2.0) + cfg.bw_weight * bc_r) + cfg.gamma * s_cr
        marginal_cost = (cfg.beta / cfg.k0) * (k_c + 0.5)
        return benefit - marginal_cost

    def _bilateral_accept(self, cand: int, requester: int) -> bool:
        """Candidate peer accepts requester iff marginal admission gain > 0."""
        if not self.G.has_node(cand) or not self.G.has_node(requester):
            return False
        if requester in self.blacklist[cand]:
            return False
        if not self.cfg.enable_bilateral:
            return True
        k_c = self.G.degree(cand)
        # Account for SWAP_REQ + SWAP_ACK/REJ control messages
        self.ctrl_msgs += 2
        self.swap_bytes += 2 * self.cfg.hdr_ctrl_bytes
        self.ctrl_bytes += 2 * self.cfg.hdr_ctrl_bytes

        # Below k_min_honest, always accept non-blacklisted peers to prevent stranding
        if k_c < self.cfg.k_min_honest:
            return True

        # Pure utility admission — unconditionally enforces k_c <= k_cap with ZERO hardcoding!
        return self._admission_gain(cand, requester) > 0.0

    # ---- Forwarding Workload & Actual Throughput Measurement ----
    def _run_forwarding_round(self):
        cfg = self.cfg
        nodes = list(self.G.nodes())
        if len(nodes) < 2:
            return
        self.round_bytes_acked = {u: 0 for u in nodes}
        # Remaining byte upload budget per node in this forwarding round
        budget = {
            u: int((logistic_bandwidth_mbps(self.G.degree(u), cfg) * 1e6 * cfg.round_duration_s) / 8.0)
            for u in nodes
        }
        pkt_b = cfg.packet_size_bytes
        num_pkts = max(1, int(cfg.pkts_per_iter_mult * len(nodes)))
        delivered = 0
        dropped_mal = 0
        dropped_cong = 0

        for _ in range(num_pkts):
            src = self.rng.choice(nodes)
            nbrs = list(self.G.neighbors(src))
            if not nbrs:
                continue
            hop1 = self.rng.choice(nbrs)
            # Check hop1 forwarding behavior & capacity
            if not self._will_forward(hop1, src):
                dropped_mal += 1
                self._record_delivery(src, hop1, acked=False, nbytes=0)
                continue
            if cfg.enable_workload_congestion and budget[hop1] < pkt_b:
                dropped_cong += 1
                # Congestion drop is NOT treated as malicious if budget is full?
                # Real receivers still observe unacked delivery (mild penalty only):
                self._record_delivery(src, hop1, acked=False, nbytes=0)
                continue
            budget[hop1] -= pkt_b
            self._record_delivery(src, hop1, acked=True, nbytes=pkt_b)

            # Forward one more hop if hop1 has another neighbor (tests 2-hop relay!)
            h1_nbrs = [w for w in self.G.neighbors(hop1) if w != src]
            if h1_nbrs:
                hop2 = self.rng.choice(h1_nbrs)
                if not self._will_forward(hop2, hop1):
                    dropped_mal += 1
                    self._record_delivery(hop1, hop2, acked=False, nbytes=0)
                    continue
                if cfg.enable_workload_congestion and budget[hop2] < pkt_b:
                    dropped_cong += 1
                    self._record_delivery(hop1, hop2, acked=False, nbytes=0)
                    continue
                budget[hop2] -= pkt_b
                self._record_delivery(hop1, hop2, acked=True, nbytes=pkt_b)
            delivered += 1

        self.round_pkts_offered = num_pkts
        self.round_pkts_delivered = delivered
        self.round_pkts_dropped_mal = dropped_mal
        self.round_pkts_dropped_cong = dropped_cong

        # Compute measured Mbps per node tier for this round
        dt = cfg.round_duration_s
        hub_mbps, leaf_mbps, mal_mbps, all_mbps = [], [], [], []
        for u in nodes:
            mbps = (self.round_bytes_acked.get(u, 0) * 8.0) / (dt * 1e6)
            all_mbps.append(mbps)
            if u in self.malicious:
                mal_mbps.append(mbps)
            elif self.G.degree(u) >= cfg.k0:
                hub_mbps.append(mbps)
            elif self.G.degree(u) <= 3:
                leaf_mbps.append(mbps)
        honest_arr = np.asarray(hub_mbps + leaf_mbps, dtype=np.float64)
        jain = 0.0
        if len(honest_arr) > 0 and np.sum(honest_arr ** 2) > 0:
            jain = float((np.sum(honest_arr) ** 2) / (len(honest_arr) * np.sum(honest_arr ** 2)))
        self.throughput_history.append({
            "step": self.step,
            "offered": num_pkts,
            "delivered": delivered,
            "goodput_ratio": delivered / num_pkts if num_pkts else 0.0,
            "drop_mal_rate": dropped_mal / num_pkts if num_pkts else 0.0,
            "drop_cong_rate": dropped_cong / num_pkts if num_pkts else 0.0,
            "hub_mbps": float(np.mean(hub_mbps)) if hub_mbps else 0.0,
            "leaf_mbps": float(np.mean(leaf_mbps)) if leaf_mbps else 0.0,
            "mal_mbps": float(np.mean(mal_mbps)) if mal_mbps else 0.0,
            "jain_honest": jain,
        })

    # ---- One Full Asynchronous OODA Iteration ----
    def step_ooda(self, compute_bc_corr: bool = False):
        cfg = self.cfg
        nodes = list(self.G.nodes())
        if cfg.use_global_bc or compute_bc_corr:
            k_s = min(len(nodes), max(20, len(nodes) // 10))
            bc = nx.betweenness_centrality(self.G, k=k_s)
            mx = max(bc.values()) if bc else 1.0
            self.global_bc = {u: (v / mx if mx > 0 else 0.0) for u, v in bc.items()}

        # 1. Forwarding round (real direct ACK observations!)
        self._run_forwarding_round()

        # 2. Sample active subset
        n_act = max(1, int(len(nodes) * cfg.rewiring_prob))
        active = self.rng.sample(nodes, n_act)
        swaps = 0
        rejects = 0
        quarantines = 0

        for u in active:
            if not self.G.has_node(u):
                continue
            self._observe_peer(u)
            nbrs = list(self.G.neighbors(u))

            # Rescue isolated peer (from churn/hub failure, NOT blacklisted!)
            if len(nbrs) == 0:
                pool = [c for c in self.memory[u] if c != u and self.G.has_node(c) and c not in self.blacklist[u]]
                if not pool:
                    pool = [c for c in nodes if c != u and c not in self.blacklist[u]]
                self.rng.shuffle(pool)
                for c in pool[:cfg.k_min_honest]:
                    if self.G.degree(c) < self.k_cap or not cfg.enable_bilateral:
                        self.G.add_edge(u, c)
                continue

            # Quarantine eviction: actively drop any blacklisted neighbor and replace it!
            bad_nbrs = [n for n in nbrs if n in self.blacklist[u]]
            if bad_nbrs and u not in self.malicious:
                target_bad = bad_nbrs[0]
                if self.G.has_edge(u, target_bad):
                    self.G.remove_edge(u, target_bad)
                    quarantines += 1
                    self.ctrl_msgs += 1
                    self.swap_bytes += self.cfg.hdr_ctrl_bytes
                    self.ctrl_bytes += self.cfg.hdr_ctrl_bytes
                    # Replace evicted link with a verified non-blacklisted candidate
                    cur_n = set(self.G.neighbors(u))
                    cands = [
                        c for c in self.memory[u]
                        if c != u and c not in cur_n and c not in self.blacklist[u] and self.G.has_node(c)
                    ]
                    if not cands and self.G.degree(u) < cfg.k_min_honest:
                        cands = [c for c in nodes if c != u and c not in cur_n and c not in self.blacklist[u]]
                    cands_s = self.rng.sample(cands, min(len(cands), cfg.sample_candidates))
                    cands_s.sort(key=lambda c: self.utility(u, c), reverse=True)
                    for c in cands_s:
                        if not self._handshake_verify(u, c):
                            continue
                        if self._bilateral_accept(c, u):
                            self.G.add_edge(u, c)
                            swaps += 1
                            break
                    continue

            # Normal optimization swap: pick worst droppable neighbor
            nbr_u = {n: self.utility(u, n) for n in nbrs}
            if cfg.enable_min_degree_guard:
                droppable = [
                    n for n in nbrs
                    if (n in self.blacklist[u]) or (self.G.degree(n) > cfg.k_min_honest)
                ]
            else:
                droppable = nbrs
            if not droppable:
                continue
            worst = min(droppable, key=lambda n: nbr_u[n])
            worst_u = nbr_u[worst]

            nbr_set = set(nbrs)
            cands = [
                c for c in self.memory[u]
                if c != u and c not in nbr_set and c not in self.blacklist[u] and self.G.has_node(c)
            ]
            if not cands:
                continue
            sample_c = self.rng.sample(cands, min(len(cands), cfg.sample_candidates))
            scored = sorted(((self.utility(u, c), c) for c in sample_c), reverse=True)

            thresh = cfg.hysteresis_eps * max(cfg.hysteresis_floor, abs(worst_u))
            for best_u, best_c in scored:
                if (best_u - worst_u) <= thresh:
                    break
                if not self._handshake_verify(u, best_c):
                    rejects += 1
                    continue
                # Re-evaluate utility after handshake degree cross-check (prevent bait-and-switch!)
                verified_u = self.utility(u, best_c)
                if (verified_u - worst_u) <= thresh:
                    rejects += 1
                    continue
                if self._bilateral_accept(best_c, u):
                    if self.G.has_edge(u, worst):
                        self.G.remove_edge(u, worst)
                    self.G.add_edge(u, best_c)
                    swaps += 1
                    # Update local ego-BC for affected nodes immediately
                    for w in (u, worst, best_c):
                        if self.G.has_node(w):
                            self.ego_bc[w] = compute_ego_betweenness(self.G, w)
                    break
                else:
                    rejects += 1

        # Refresh ego-BC for any active nodes whose neighbor sets shifted
        for u in active:
            if self.G.has_node(u):
                self.ego_bc[u] = compute_ego_betweenness(self.G, u)

        self.step += 1
        self.swaps_per_iter.append(swaps)
        self.rejections_per_iter.append(rejects)
        self.quarantines_per_iter.append(quarantines)
        degs = dict(self.G.degree())
        self.max_deg_history.append(max(degs.values()) if degs else 0)
        honest_iso = sum(1 for u in nodes if u not in self.malicious and degs.get(u, 0) == 0)
        self.honest_iso_history.append(honest_iso)
        if self.malicious:
            def_h_deg = np.mean([
                sum(1 for w in self.G.neighbors(d) if w not in self.malicious)
                for d in self.malicious if self.G.has_node(d)
            ])
            self.def_honest_deg_history.append(float(def_h_deg))
            if self.isolation_step is None and def_h_deg < 0.5:
                self.isolation_step = self.step

        if compute_bc_corr:
            rho_s = spearman_rank_corr(
                [self.ego_bc.get(u, 0.0) for u in nodes],
                [self.global_bc.get(u, 0.0) for u in nodes],
            )
            self.bc_spearman_history.append((self.step, rho_s))

    def run(self, bc_corr_steps: Tuple[int, ...] = ()) -> None:
        if 0 in bc_corr_steps:
            nodes = list(self.G.nodes())
            k_s = min(len(nodes), max(20, len(nodes) // 10))
            bc = nx.betweenness_centrality(self.G, k=k_s)
            mx = max(bc.values()) if bc else 1.0
            self.global_bc = {u: (v / mx if mx > 0 else 0.0) for u, v in bc.items()}
            rho0 = spearman_rank_corr(
                [self.ego_bc.get(u, 0.0) for u in nodes],
                [self.global_bc.get(u, 0.0) for u in nodes],
            )
            self.bc_spearman_history.append((0, rho0))
        for s in range(1, self.cfg.iterations + 1):
            self.step_ooda(compute_bc_corr=(s in bc_corr_steps))

    # ---- Equilibrium Regret Check ----
    def mean_equilibrium_regret(self, sample_n: int = 100) -> Tuple[float, float]:
        """Return (mean_regret, frac_zero_regret) across sampled honest nodes."""
        nodes = [u for u in self.G.nodes() if u not in self.malicious]
        if len(nodes) > sample_n:
            nodes = self.rng.sample(nodes, sample_n)
        regrets = []
        zeros = 0
        for u in nodes:
            nbrs = list(self.G.neighbors(u))
            if not nbrs:
                regrets.append(0.0)
                zeros += 1
                continue
            droppable = [
                n for n in nbrs
                if not self.cfg.enable_min_degree_guard or n in self.blacklist[u] or self.G.degree(n) > self.cfg.k_min_honest
            ]
            if not droppable:
                regrets.append(0.0)
                zeros += 1
                continue
            wu = min(self.utility(u, n) for n in droppable)
            thresh = self.cfg.hysteresis_eps * max(self.cfg.hysteresis_floor, abs(wu))
            cands = [
                c for c in self.memory[u]
                if c != u and c not in nbrs and c not in self.blacklist[u] and self.G.has_node(c)
                and (not self.cfg.enable_bilateral or self.G.degree(c) < self.k_cap)
            ]
            best_r = 0.0
            for c in cands:
                if self.cfg.enable_bilateral and self._admission_gain(c, u) <= 0.0:
                    continue
                gap = self.utility(u, c) - wu - thresh
                if gap > best_r:
                    best_r = gap
            regrets.append(best_r)
            if best_r <= 1e-9:
                zeros += 1
        return float(np.mean(regrets)), zeros / max(1, len(nodes))

    # ---- Build Core-Hub Compact Bloom Directory ----
    def build_core_bloom_directory(self) -> Tuple[Set[int], Dict[int, CompactBloom], int]:
        """
        Each honest core hub (deg >= k0) summarizes its 1-hop attached leaves (plus self)
        into a compact Bloom filter (fp_rate = cfg.bloom_fp_rate), synced across core hubs only.
        Returns (core_set, bloom_map, total_sync_bytes).
        """
        # Oracle-free core identification: strictly degree >= k0 (no ground-truth malicious check!)
        core = {u for u in self.G.nodes() if self.G.degree(u) >= self.cfg.k0}
        blooms: Dict[int, CompactBloom] = {}
        sync_bytes = 0
        for h in core:
            items = [h] + [w for w in self.G.neighbors(h)]
            bf = CompactBloom(len(items), self.cfg.bloom_fp_rate)
            for it in items:
                bf.add(it)
            blooms[h] = bf
        # Cost of distributing each hub's Bloom summary to other core hubs (gossip over core)
        per_hub_bytes = sum(bf.nbytes for bf in blooms.values())
        # Each core hub receives all other hubs' summaries once per directory epoch
        sync_bytes = per_hub_bytes * max(0, len(core) - 1) if len(core) > 1 else 0
        # Account for compact Bloom size (actual bytes transferred across core overlay)
        return core, blooms, sync_bytes

    # ---- Search Evaluation (3 Progressive Routing Modes) ----
    def evaluate_search(
        self, mode: str = "core_bloom", num_queries: int = 200,
        respect_malicious: bool = True, seed: Optional[int] = None,
    ) -> Dict[str, float]:
        """
        mode: 'greedy' | 'bt_1hop' | 'core_bloom'
        Returns dict: ssr_pct, avg_hops, msgs_per_query, bytes_per_query, bloom_sync_bytes_per_node
        """
        q_rng = random.Random(seed if seed is not None else self.cfg.seed + 999)
        nodes = [u for u in self.G.nodes() if (not respect_malicious or u not in self.malicious)]
        if len(nodes) < 2:
            return {"ssr_pct": 0.0, "avg_hops": 0.0, "msgs_per_query": 0.0, "bytes_per_query": 0.0, "bloom_sync_bytes_per_node": 0.0}

        core, blooms, bloom_sync_bytes = ({}, {}, 0) if mode != "core_bloom" else self.build_core_bloom_directory()
        success = 0
        total_hops = 0
        total_msgs = 0
        total_bytes = 0
        ttl = self.cfg.ttl
        hdr_b = self.cfg.hdr_query_bytes

        for _ in range(num_queries):
            src, tgt = q_rng.sample(nodes, 2)
            found = False
            hops = 0
            msgs = 0
            q_bytes = 0

            if mode == "greedy":
                # Pure single-path degree-gradient ascent (no backtracking, no 1-hop index, no Bloom)
                curr = src
                path = [src]
                for _step in range(ttl):
                    if respect_malicious and self._is_actively_malicious(curr) and curr != src:
                        break
                    if self.G.has_edge(curr, tgt):
                        hops += 1; msgs += 1; q_bytes += hdr_b + self.cfg.ack_bytes
                        found = True
                        break
                    valid = [n for n in self.G.neighbors(curr) if n not in path and (not respect_malicious or n not in self.blacklist[curr])]
                    if not valid:
                        break
                    nxt = max(valid, key=lambda n: self._effective_degree(curr, n) if curr in self.obs_deg_adv else self.G.degree(n))
                    msgs += 1; q_bytes += hdr_b; hops += 1
                    path.append(nxt)
                    curr = nxt
                    if curr == tgt:
                        found = True; q_bytes += self.cfg.ack_bytes
                        break

            elif mode == "bt_1hop":
                # Greedy degree ascent with recursive backtracking + live 1-hop neighbor index
                curr = src
                path = [src]
                dead: Set[int] = set()
                bt_used = 0
                while hops < ttl and bt_used <= self.cfg.max_backtracks:
                    if respect_malicious and self._is_actively_malicious(curr) and curr != src:
                        if len(path) >= 2:
                            dead.add(curr); path.pop(); curr = path[-1]
                            bt_used += 1; msgs += 1; q_bytes += self.cfg.backtrack_bytes
                            continue
                        break
                    if self.G.has_edge(curr, tgt):
                        hops += 1; msgs += 1; q_bytes += hdr_b + self.cfg.ack_bytes
                        found = True
                        break
                    # Live 1-hop neighbor content table lookup (direct neighbors advertise their attached items)
                    bridge = next(
                        (n for n in self.G.neighbors(curr)
                         if self.G.has_edge(n, tgt) and n not in dead and (not respect_malicious or n not in self.blacklist[curr])),
                        None,
                    )
                    if bridge is not None:
                        msgs += 1; q_bytes += hdr_b; hops += 1
                        if not (respect_malicious and self._is_actively_malicious(bridge)):
                            msgs += 1; q_bytes += hdr_b + self.cfg.ack_bytes; hops += 1
                            found = True; break
                        dead.add(bridge)
                    valid = [n for n in self.G.neighbors(curr) if n not in path and n not in dead and (not respect_malicious or n not in self.blacklist[curr])]
                    if not valid:
                        if len(path) >= 2:
                            dead.add(curr); path.pop(); curr = path[-1]
                            bt_used += 1; msgs += 1; q_bytes += self.cfg.backtrack_bytes
                            continue
                        break
                    nxt = max(valid, key=lambda n: self._effective_degree(curr, n) if curr in self.obs_deg_adv else self.G.degree(n))
                    msgs += 1; q_bytes += hdr_b; hops += 1
                    path.append(nxt); curr = nxt
                    if curr == tgt:
                        found = True; q_bytes += self.cfg.ack_bytes
                        break

            elif mode == "core_bloom":
                # Live 1-hop check, gradient ascent to core hub, then Bloom-directed jump (no flooding, oracle-free!)
                curr = src
                path = [src]
                visited_hubs: Set[int] = set()
                dead = set()
                bt_used = 0
                dist_cache: Dict[Tuple[int, int], int] = {}
                while hops < ttl and bt_used <= self.cfg.max_backtracks:
                    if respect_malicious and self._is_actively_malicious(curr) and curr != src:
                        if len(path) >= 2:
                            dead.add(curr); path.pop(); curr = path[-1]
                            bt_used += 1; msgs += 1; q_bytes += self.cfg.backtrack_bytes
                            continue
                        break
                    # Direct 1-hop resolution
                    if self.G.has_edge(curr, tgt):
                        hops += 1; msgs += 1; q_bytes += hdr_b + self.cfg.ack_bytes
                        found = True
                        break
                    # Live 1-hop neighbor table lookup
                    bridge = next(
                        (n for n in self.G.neighbors(curr)
                         if self.G.has_edge(n, tgt) and n not in dead and (not respect_malicious or n not in self.blacklist[curr])),
                        None,
                    )
                    if bridge is not None:
                        msgs += 1; q_bytes += hdr_b; hops += 1
                        if not (respect_malicious and self._is_actively_malicious(bridge)):
                            msgs += 1; q_bytes += hdr_b + self.cfg.ack_bytes; hops += 1
                            found = True; break
                        dead.add(bridge)
                    # Core-hub Bloom lookup (no flooding, oracle-free!)
                    if curr in core and curr not in visited_hubs:
                        visited_hubs.add(curr)
                        matches = [
                            h for h, bf in blooms.items()
                            if h != curr and tgt in bf and (not respect_malicious or h not in self.blacklist[curr])
                        ]
                        for h in matches:
                            if hops >= ttl:
                                break
                            ck = (curr, h) if curr < h else (h, curr)
                            if ck not in dist_cache:
                                try:
                                    dist_cache[ck] = nx.shortest_path_length(self.G, curr, h)
                                except nx.NetworkXNoPath:
                                    dist_cache[ck] = 10**9
                            jump_hops = dist_cache[ck]
                            if jump_hops > ttl - hops:
                                continue
                            msgs += jump_hops; q_bytes += jump_hops * hdr_b; hops += jump_hops
                            if respect_malicious and self._is_actively_malicious(h):
                                continue
                            if self.G.has_edge(h, tgt):
                                hops += 1; msgs += 1; q_bytes += hdr_b + self.cfg.ack_bytes
                                found = True
                                break
                        if found:
                            break
                    # Ascend toward highest-degree unvisited non-blacklisted neighbor
                    valid = [n for n in self.G.neighbors(curr) if n not in path and n not in dead and (not respect_malicious or n not in self.blacklist[curr])]
                    if not valid:
                        if len(path) >= 2:
                            dead.add(curr); path.pop(); curr = path[-1]
                            bt_used += 1; msgs += 1; q_bytes += self.cfg.backtrack_bytes
                            continue
                        break
                    core_nbrs = [n for n in valid if n in core and n not in visited_hubs]
                    if core_nbrs:
                        nxt = max(core_nbrs, key=lambda n: self._effective_degree(curr, n) if curr in self.obs_deg_adv else self.G.degree(n))
                    else:
                        nxt = max(valid, key=lambda n: self._effective_degree(curr, n) if curr in self.obs_deg_adv else self.G.degree(n))
                    msgs += 1; q_bytes += hdr_b; hops += 1
                    path.append(nxt); curr = nxt
                    if curr == tgt:
                        found = True; q_bytes += self.cfg.ack_bytes
                        break
            else:
                raise ValueError(f"Unknown routing mode: {mode}")

            if found:
                success += 1
                total_hops += hops
            total_msgs += msgs
            total_bytes += q_bytes

        return {
            "ssr_pct": round(100.0 * success / num_queries, 2),
            "avg_hops": round(total_hops / success, 3) if success > 0 else 0.0,
            "msgs_per_query": round(total_msgs / num_queries, 3),
            "bytes_per_query": round(total_bytes / num_queries, 1),
            "bloom_sync_bytes_per_node": round(bloom_sync_bytes / max(1, len(self.G)), 1),
        }

    # ---- Summary Metrics ----
    def topology_metrics(self) -> Dict[str, float]:
        G = self.G
        n = len(G)
        if n == 0:
            return {}
        comps = list(nx.connected_components(G))
        gc = max(comps, key=len)
        sub = G.subgraph(gc)
        gc_frac = len(gc) / n

        if len(sub) > 1000:
            sample = self.rng.sample(list(sub.nodes()), 100)
            dists = []
            for u in sample:
                dists.extend(nx.single_source_shortest_path_length(sub, u).values())
            apl = float(np.mean(dists)) if dists else 0.0
            cc = float(nx.average_clustering(G, nodes=self.rng.sample(list(G.nodes()), 100)))
        else:
            apl = float(nx.average_shortest_path_length(sub)) if len(sub) > 1 else 0.0
            cc = float(nx.average_clustering(G))

        degs = dict(G.degree())
        core_nodes = [u for u, d in degs.items() if d >= self.cfg.k0]
        try:
            r = float(nx.degree_assortativity_coefficient(G))
            if math.isnan(r):
                r = 0.0
        except Exception:
            r = 0.0

        # Borgatti-Everett correlation (subsampled if n > 1500)
        node_list = list(G.nodes())
        if n > 1500:
            node_list = self.rng.sample(node_list, 1000)
        sub_cp = G.subgraph(node_list)
        adj = nx.to_numpy_array(sub_cp, nodelist=node_list)
        ii, jj = np.triu_indices(len(node_list), k=1)
        A = adj[ii, jj]
        is_c = np.array([degs[u] >= self.cfg.k0 for u in node_list], dtype=bool)
        Delta = (is_c[ii] | is_c[jj]).astype(np.float64)
        cp_rho = 0.0
        if np.std(A) > 1e-9 and np.std(Delta) > 1e-9:
            cp_rho = float(np.corrcoef(A, Delta)[0, 1])

        return {
            "gc_frac_pct": round(100.0 * gc_frac, 2),
            "apl": round(apl, 4),
            "cc": round(cc, 4),
            "max_deg": int(max(degs.values())) if degs else 0,
            "k_cap": int(self.k_cap),
            "core_size": len(core_nodes),
            "core_frac_pct": round(100.0 * len(core_nodes) / n, 2),
            "assortativity": round(r, 4),
            "cp_rho": round(cp_rho, 4),
        }

    def isolation_metrics(self) -> Dict[str, float]:
        G = self.G
        honest = [u for u in G.nodes() if u not in self.malicious]
        mal = [u for u in G.nodes() if u in self.malicious]
        fpr = 100.0 * sum(1 for u in honest if G.degree(u) == 0) / max(1, len(honest))
        if not mal:
            return {"fpr_pct": round(fpr, 2), "fnr_honest_link_pct": 0.0, "fnr_total_deg_pct": 0.0, "mal_honest_deg": 0.0, "mal_total_deg": 0.0, "tti": 0}
        # Malicious nodes retaining >= 1 link to an honest peer (true exposure!)
        fnr_honest = 100.0 * sum(
            1 for m in mal if any(w not in self.malicious for w in G.neighbors(m))
        ) / len(mal)
        fnr_total = 100.0 * sum(1 for m in mal if G.degree(m) > 0) / len(mal)
        mal_h_deg = float(np.mean([sum(1 for w in G.neighbors(m) if w not in self.malicious) for m in mal]))
        mal_t_deg = float(np.mean([G.degree(m) for m in mal]))
        return {
            "fpr_pct": round(fpr, 2),
            "fnr_honest_link_pct": round(fnr_honest, 2),
            "fnr_total_deg_pct": round(fnr_total, 2),
            "mal_honest_deg": round(mal_h_deg, 3),
            "mal_total_deg": round(mal_t_deg, 3),
            "tti": self.isolation_step if self.isolation_step is not None else self.cfg.iterations,
        }


# =====================================================================
# Exact Potential Subgame (for Verification of Theorem 1!)
# =====================================================================
def run_symmetric_potential_subgame(num_nodes: int = 100, iterations: int = 500, seed: int = 0,
                                    alpha: float = 2.0, beta: float = 2.5, gamma: float = 1.0, k0: int = 10):
    """
    Symmetric core edge-formation game with exact potential function:
        Phi(G) = sum_{v in V} [ F(k_v) - C(k_v) ] + gamma * T_tri(G)
    where F(k) = sum_{r=1}^{k} alpha*ln(1+r), C(k) = (beta/(2*k0))*k^2, and T_tri(G) = #triangles.
    Under bilateral edge addition (if Delta Phi > Delta_min) or unilateral deletion
    (if -Delta Phi > Delta_min), EVERY accepted action strictly increases Phi(G).
    """
    rng = random.Random(seed)
    G = init_connected_er(num_nodes, 4, seed)

    def F(k):
        return sum(alpha * math.log(1.0 + r) for r in range(1, k + 1))

    def C(k):
        return (beta / (2.0 * k0)) * (k * k)

    def phi(graph):
        node_val = sum(F(d) - C(d) for _, d in graph.degree())
        tri = sum(nx.triangles(graph).values()) // 3
        return node_val + gamma * tri

    delta_min = 1e-3
    cur_phi = phi(G)
    phi_hist = [cur_phi]
    decreases = 0
    moves = 0
    nodes = list(G.nodes())
    for _ in range(iterations):
        u, v = rng.sample(nodes, 2)
        if G.has_edge(u, v):
            # Test deletion marginal change
            ku, kv = G.degree(u), G.degree(v)
            common = len(set(G.neighbors(u)) & set(G.neighbors(v)))
            dphi = -(alpha * math.log(1.0 + ku) - (beta / k0) * (ku - 0.5)
                     + alpha * math.log(1.0 + kv) - (beta / k0) * (kv - 0.5)
                     + gamma * common)
            if dphi > delta_min:
                G.remove_edge(u, v)
                new_phi = phi(G)
                if new_phi < cur_phi - 1e-9:
                    decreases += 1
                cur_phi = new_phi
                phi_hist.append(cur_phi)
                moves += 1
        else:
            ku, kv = G.degree(u), G.degree(v)
            common = len(set(G.neighbors(u)) & set(G.neighbors(v)))
            dphi = (alpha * math.log(1.0 + ku + 1) - (beta / k0) * (ku + 0.5)
                    + alpha * math.log(1.0 + kv + 1) - (beta / k0) * (kv + 0.5)
                    + gamma * common)
            if dphi > delta_min:
                G.add_edge(u, v)
                new_phi = phi(G)
                if new_phi < cur_phi - 1e-9:
                    decreases += 1
                cur_phi = new_phi
                phi_hist.append(cur_phi)
                moves += 1
    return {
        "num_nodes": num_nodes,
        "seed": seed,
        "moves": moves,
        "decreases": decreases,
        "phi_initial": round(phi_hist[0], 3),
        "phi_final": round(phi_hist[-1], 3),
        "max_deg": max(dict(G.degree()).values()),
    }
