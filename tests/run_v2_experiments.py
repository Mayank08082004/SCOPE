"""
Reproducible SCOPE v2 Experiment Suite (IEEE/ACM Transactions on Networking)
===========================================================================
Saves raw per-seed CSVs and aggregated mean +/- std summaries under results/v2/:
  - Exp 1: Convergence, Degree Ceiling (beta=2.0,2.5,3.0), Ego-BC Fidelity,
           and Component-Necessity Ablation (N=300, 500; 10 seeds / 5 seeds)
  - Exp 2: Established P2P Protocol Comparison (N=500, 5 seeds, 200 queries/seed)
           Gnutella (TTL=3,5), RW (k=1,4), GIA, BA+Greedy, Chord DHT,
           SCOPE-Greedy, SCOPE-BT+1hop, SCOPE-CoreBloom
  - Exp 3: Actual Forwarding Throughput & Adversarial Isolation (N=500, 5 seeds)
           All 4 attackers x ratios {5, 10, 20, 30}%, plus v1-style baseline at 20%
  - Exp 4: Random 10% Churn vs Targeted Top-5% / Top-10% Hub Failures (N=500, 5 seeds)
           SCOPE v2 vs BA+Greedy vs GIA vs Chord DHT
  - Exp 5: Large-Scale Scaling (N=1000, 5000, 10000; 3 seeds for 1k/5k, 1-2 seeds for 10k)
  - Exp 6: Exact Potential Subgame Verification (N=100, 5 seeds, 1000 proposals)
"""

import csv
import math
import os
import random
import resource
import sys
import time
from typing import Dict, List

import networkx as nx
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from src.scope_v2 import (
    ScopeV2Config,
    ScopeV2Simulator,
    exact_degree_ceiling,
    run_symmetric_potential_subgame,
)
from tests.p2p_baselines import (
    ChordDHT,
    build_gia_overlay,
    eval_ba_greedy,
    eval_gia_search,
    eval_gnutella_flood,
    eval_k_random_walk,
)

OUT_DIR = os.path.join(ROOT, "results", "v2")
os.makedirs(OUT_DIR, exist_ok=True)

BLOOM_EPOCH_ITERS = 10


def peak_rss_mib() -> float:
    r = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if sys.platform == "darwin":
        return r / (1024.0 * 1024.0)
    return r / 1024.0


def write_csv(filename: str, rows: List[Dict]):
    if not rows:
        return
    path = os.path.join(OUT_DIR, filename)
    keys = list(rows[0].keys())
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(rows)
    print(f"  [saved] {path} ({len(rows)} rows)", flush=True)


def agg_rows(rows: List[Dict], group_keys: List[str], metric_keys: List[str]) -> List[Dict]:
    groups: Dict[tuple, List[Dict]] = {}
    for r in rows:
        gk = tuple(r[k] for k in group_keys)
        groups.setdefault(gk, []).append(r)
    out = []
    for gk, items in groups.items():
        rec = {k: v for k, v in zip(group_keys, gk)}
        rec["n_seeds"] = len(items)
        for mk in metric_keys:
            vals = [float(x[mk]) for x in items]
            rec[f"{mk}_mean"] = round(float(np.mean(vals)), 4)
            rec[f"{mk}_std"] = round(float(np.std(vals, ddof=1)) if len(vals) > 1 else 0.0, 4)
        out.append(rec)
    return out


# =====================================================================
# EXP 1: Convergence, Degree Ceiling, Ego-BC Fidelity & Ablation
# =====================================================================
def run_exp1():
    print("\n=== EXP 1: Convergence, Degree Ceiling, Ego-BC & Ablation ===", flush=True)
    # 1A: Trajectory (N=500, 10 seeds, 80 steps, beta=2.0)
    traj_rows = []
    final_rows = []
    corr_rows = []
    corr_steps = (0, 10, 20, 40, 60, 80)

    for N in (300, 500):
        n_seeds = 10
        for seed in range(n_seeds):
            cfg = ScopeV2Config(num_nodes=N, iterations=80, beta=2.0, seed=seed)
            sim = ScopeV2Simulator(cfg)
            init_apl = nx.average_shortest_path_length(sim.G)
            sim.run(bc_corr_steps=corr_steps)
            tm = sim.topology_metrics()
            reg_mean, reg_zero = sim.mean_equilibrium_regret(150)
            cb = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 1000)
            bt = sim.evaluate_search("bt_1hop", num_queries=200, seed=seed + 1000)
            gr = sim.evaluate_search("greedy", num_queries=200, seed=seed + 1000)
            gossip_swap_b = sim.ctrl_bytes / (N * cfg.iterations)
            final_rows.append({
                "N": N, "beta": 2.0, "seed": seed,
                "init_apl": round(init_apl, 4),
                "final_apl": tm["apl"],
                "apl_red_pct": round(100.0 * (init_apl - tm["apl"]) / init_apl, 2),
                "cc": tm["cc"],
                "max_deg": tm["max_deg"], "k_cap": tm["k_cap"],
                "core_frac_pct": tm["core_frac_pct"],
                "assortativity": tm["assortativity"], "cp_rho": tm["cp_rho"],
                "honest_iso_final": sim.honest_iso_history[-1],
                "swaps_final": sim.swaps_per_iter[-1],
                "regret_mean": round(reg_mean, 4),
                "regret_zero_pct": round(100.0 * reg_zero, 2),
                "greedy_ssr": gr["ssr_pct"], "bt_ssr": bt["ssr_pct"], "cb_ssr": cb["ssr_pct"],
                "cb_hops": cb["avg_hops"], "cb_msgs": cb["msgs_per_query"],
                "gossip_swap_b": round(gossip_swap_b, 2),
                "bloom_epoch_b": cb["bloom_sync_bytes_per_node"],
                "total_ctrl_b": round(gossip_swap_b + cb["bloom_sync_bytes_per_node"] / BLOOM_EPOCH_ITERS, 2),
                "bc_spearman_final": round(sim.bc_spearman_history[-1][1], 4),
            })
            for st, rho in sim.bc_spearman_history:
                corr_rows.append({"N": N, "seed": seed, "step": st, "spearman_rho": round(rho, 4)})
            if N == 500:
                for it_idx in range(80):
                    traj_rows.append({
                        "seed": seed, "step": it_idx + 1,
                        "swaps": sim.swaps_per_iter[it_idx],
                        "rejects": sim.rejections_per_iter[it_idx],
                        "max_deg": sim.max_deg_history[it_idx],
                        "honest_iso": sim.honest_iso_history[it_idx],
                    })
        print(f"  [1A] N={N} (10 seeds) done", flush=True)

    # 1B: Beta degree-ceiling verification (N=500, 5 seeds, beta=2.0,2.5,3.0)
    beta_rows = []
    for beta in (2.0, 2.5, 3.0):
        k_cap = exact_degree_ceiling(2.0, beta, 1.0, 0.5, 10)
        for seed in range(5):
            cfg = ScopeV2Config(num_nodes=500, iterations=60, beta=beta, seed=seed)
            sim = ScopeV2Simulator(cfg)
            init_apl = nx.average_shortest_path_length(sim.G)
            sim.run()
            tm = sim.topology_metrics()
            cb = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 1000)
            beta_rows.append({
                "beta": beta, "k_cap": k_cap, "seed": seed,
                "max_deg": tm["max_deg"], "peak_max_deg": max(sim.max_deg_history),
                "violates_cap": int(max(sim.max_deg_history) > k_cap),
                "core_frac_pct": tm["core_frac_pct"],
                "apl": tm["apl"], "apl_red_pct": round(100.0 * (init_apl - tm["apl"]) / init_apl, 2),
                "cc": tm["cc"], "assortativity": tm["assortativity"], "cp_rho": tm["cp_rho"],
                "cb_ssr": cb["ssr_pct"], "cb_hops": cb["avg_hops"],
                "gossip_swap_b": round(sim.ctrl_bytes / (500 * 60), 2),
                "bloom_epoch_b": cb["bloom_sync_bytes_per_node"],
            })
        print(f"  [1B] beta={beta} (k_cap={k_cap}) done", flush=True)

    # 1C: Component-Necessity Ablation (N=500, 5 seeds, 60 steps)
    abl_specs = [
        ("SCOPE-v2-Full", dict(beta=2.0, use_ego_bc=True, use_global_bc=False, gamma=1.0, eta=2.0,
                               enable_bilateral=True, enable_min_degree_guard=True,
                               enable_degree_crosscheck=True, enable_lie_detection=True, enable_quarantine=True)),
        ("SCOPE-GlobalBC", dict(beta=2.0, use_ego_bc=False, use_global_bc=True, gamma=1.0, eta=2.0,
                                enable_bilateral=True, enable_min_degree_guard=True,
                                enable_degree_crosscheck=True, enable_lie_detection=True, enable_quarantine=True)),
        ("SCOPE-NoBC", dict(beta=2.0, use_ego_bc=False, use_global_bc=False, bw_weight=0.0, gamma=1.0, eta=2.0,
                            enable_bilateral=True, enable_min_degree_guard=True,
                            enable_degree_crosscheck=True, enable_lie_detection=True, enable_quarantine=True)),
        ("SCOPE-NoCluster", dict(beta=2.0, use_ego_bc=True, use_global_bc=False, gamma=0.0, eta=2.0,
                                 enable_bilateral=True, enable_min_degree_guard=True,
                                 enable_degree_crosscheck=True, enable_lie_detection=True, enable_quarantine=True)),
        ("SCOPE-v1-Unilateral", dict(beta=2.0, use_ego_bc=False, use_global_bc=True, gamma=1.0, eta=0.0,
                                     enable_bilateral=False, enable_min_degree_guard=False,
                                     enable_degree_crosscheck=False, enable_lie_detection=False, enable_quarantine=False)),
    ]
    abl_rows = []
    for name, kw in abl_specs:
        for seed in range(5):
            cfg = ScopeV2Config(num_nodes=500, iterations=60, seed=seed, **kw)
            sim = ScopeV2Simulator(cfg)
            sim.run()
            tm = sim.topology_metrics()
            cb = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 1000)
            gr = sim.evaluate_search("greedy", num_queries=200, seed=seed + 1000)
            abl_rows.append({
                "variant": name, "seed": seed,
                "gc_frac_pct": tm["gc_frac_pct"],
                "max_deg": tm["max_deg"], "k_cap": tm["k_cap"],
                "honest_iso_cnt": sim.honest_iso_history[-1],
                "honest_iso_pct": round(100.0 * sim.honest_iso_history[-1] / 500.0, 2),
                "apl": tm["apl"], "cc": tm["cc"],
                "assortativity": tm["assortativity"], "cp_rho": tm["cp_rho"],
                "greedy_ssr": gr["ssr_pct"], "cb_ssr": cb["ssr_pct"],
                "cb_hops": cb["avg_hops"], "cb_msgs": cb["msgs_per_query"],
            })
        print(f"  [1C] variant={name} done", flush=True)

    write_csv("exp1_convergence_traj.csv", traj_rows)
    write_csv("exp1_convergence_traj_summary.csv",
              agg_rows(traj_rows, ["step"], ["swaps", "rejects", "max_deg", "honest_iso"]))
    write_csv("exp1_final.csv", final_rows)
    write_csv("exp1_final_summary.csv",
              agg_rows(final_rows, ["N", "beta"], [
                  "init_apl", "final_apl", "apl_red_pct", "cc", "max_deg", "core_frac_pct",
                  "assortativity", "cp_rho", "honest_iso_final", "swaps_final",
                  "regret_mean", "regret_zero_pct", "greedy_ssr", "bt_ssr", "cb_ssr",
                  "cb_hops", "cb_msgs", "gossip_swap_b", "bloom_epoch_b", "total_ctrl_b", "bc_spearman_final"
              ]))
    write_csv("exp1_egobc_spearman.csv", corr_rows)
    write_csv("exp1_egobc_spearman_summary.csv",
              agg_rows(corr_rows, ["N", "step"], ["spearman_rho"]))
    write_csv("exp1_beta_ceiling.csv", beta_rows)
    write_csv("exp1_beta_ceiling_summary.csv",
              agg_rows(beta_rows, ["beta", "k_cap"], [
                  "max_deg", "peak_max_deg", "violates_cap", "core_frac_pct",
                  "apl", "apl_red_pct", "cc", "assortativity", "cp_rho",
                  "cb_ssr", "cb_hops", "gossip_swap_b", "bloom_epoch_b"
              ]))
    write_csv("exp1_ablation.csv", abl_rows)
    write_csv("exp1_ablation_summary.csv",
              agg_rows(abl_rows, ["variant"], [
                  "gc_frac_pct", "max_deg", "honest_iso_pct", "apl", "cc",
                  "assortativity", "cp_rho", "greedy_ssr", "cb_ssr", "cb_hops", "cb_msgs"
              ]))


# =====================================================================
# EXP 2: Established P2P Protocol Comparison (N=500, 5 seeds)
# =====================================================================
def run_exp2():
    print("\n=== EXP 2: P2P Protocol Comparison (N=500, 5 seeds) ===", flush=True)
    rows = []
    for seed in range(5):
        cfg = ScopeV2Config(num_nodes=500, iterations=60, beta=2.0, seed=seed)
        sim = ScopeV2Simulator(cfg)
        sim.run()
        gs_ctrl = sim.ctrl_bytes / (500 * 60)

        for mode, label in [("greedy", "SCOPE-Greedy"), ("bt_1hop", "SCOPE-BT+1hop"), ("core_bloom", "SCOPE-CoreBloom")]:
            res = sim.evaluate_search(mode, num_queries=200, seed=seed + 2000)
            bloom_iter = res["bloom_sync_bytes_per_node"] / BLOOM_EPOCH_ITERS if mode == "core_bloom" else 0.0
            rows.append({
                "protocol": label, "seed": seed,
                "ssr_pct": res["ssr_pct"], "avg_hops": res["avg_hops"],
                "msgs_per_query": res["msgs_per_query"], "bytes_per_query": res["bytes_per_query"],
                "ctrl_bytes_per_node_iter": round(gs_ctrl + bloom_iter, 2),
                "bloom_epoch_bytes_per_node": res["bloom_sync_bytes_per_node"],
            })

        # Unstructured flooding & random walks on same SCOPE overlay (and compare vs native ER too? Use ER for classic unstructured!)
        G_er = nx.erdos_renyi_graph(500, 4.0 / 500.0, seed=seed)
        if not nx.is_connected(G_er):
            comps = [list(c) for c in nx.connected_components(G_er)]
            rng_c = random.Random(seed)
            for i in range(len(comps) - 1):
                G_er.add_edge(rng_c.choice(comps[i]), rng_c.choice(comps[i + 1]))

        for ttl in (3, 5):
            rf = eval_gnutella_flood(G_er, ttl=ttl, num_queries=200, seed=seed + 2000)
            rows.append({
                "protocol": f"Gnutella-Flood (TTL={ttl})", "seed": seed,
                "ssr_pct": rf["ssr_pct"], "avg_hops": rf["avg_hops"],
                "msgs_per_query": rf["msgs_per_query"], "bytes_per_query": rf["bytes_per_query"],
                "ctrl_bytes_per_node_iter": rf["ctrl_bytes_per_node_iter"],
                "bloom_epoch_bytes_per_node": 0.0,
            })

        for kw in (1, 4):
            rw = eval_k_random_walk(G_er, k_walkers=kw, ttl=20, num_queries=200, seed=seed + 2000)
            rows.append({
                "protocol": f"RW-{kw} (TTL=20)", "seed": seed,
                "ssr_pct": rw["ssr_pct"], "avg_hops": rw["avg_hops"],
                "msgs_per_query": rw["msgs_per_query"], "bytes_per_query": rw["bytes_per_query"],
                "ctrl_bytes_per_node_iter": rw["ctrl_bytes_per_node_iter"],
                "bloom_epoch_bytes_per_node": 0.0,
            })

        G_gia, caps, gia_cb = build_gia_overlay(500, 4, seed)
        rg = eval_gia_search(G_gia, caps, ttl=20, num_queries=200, seed=seed + 2000)
        rows.append({
            "protocol": "GIA (Chawathe 2003)", "seed": seed,
            "ssr_pct": rg["ssr_pct"], "avg_hops": rg["avg_hops"],
            "msgs_per_query": rg["msgs_per_query"], "bytes_per_query": rg["bytes_per_query"],
            "ctrl_bytes_per_node_iter": gia_cb,
            "bloom_epoch_bytes_per_node": 0.0,
        })

        rba = eval_ba_greedy(500, m=2, ttl=20, num_queries=200, seed=seed + 2000)
        rows.append({
            "protocol": "BA+Greedy", "seed": seed,
            "ssr_pct": rba["ssr_pct"], "avg_hops": rba["avg_hops"],
            "msgs_per_query": rba["msgs_per_query"], "bytes_per_query": rba["bytes_per_query"],
            "ctrl_bytes_per_node_iter": 0.0,
            "bloom_epoch_bytes_per_node": 0.0,
        })

        ch = ChordDHT(500, seed=seed)
        rc = ch.eval_search(ttl=20, num_queries=200, seed=seed + 2000)
        rows.append({
            "protocol": "Chord DHT (Stoica 2001)", "seed": seed,
            "ssr_pct": rc["ssr_pct"], "avg_hops": rc["avg_hops"],
            "msgs_per_query": rc["msgs_per_query"], "bytes_per_query": rc["bytes_per_query"],
            "ctrl_bytes_per_node_iter": ch.ctrl_bytes_per_node_iter(churn_rate=0.0),
            "bloom_epoch_bytes_per_node": 0.0,
        })
        print(f"  seed {seed} done", flush=True)

    write_csv("exp2_p2p_protocols.csv", rows)
    write_csv("exp2_p2p_protocols_summary.csv",
              agg_rows(rows, ["protocol"], [
                  "ssr_pct", "avg_hops", "msgs_per_query", "bytes_per_query",
                  "ctrl_bytes_per_node_iter", "bloom_epoch_bytes_per_node"
              ]))


# =====================================================================
# EXP 3: Actual Forwarding Throughput & Adversarial Isolation
# =====================================================================
def run_exp3():
    print("\n=== EXP 3: Actual Throughput & Adversarial Isolation (N=500, 5 seeds) ===", flush=True)
    attackers = ("naive_liar", "intermittent_dropper", "colluding_sybil", "sleeper")
    ratios = (0.05, 0.10, 0.20, 0.30)
    rows = []

    for at in attackers:
        for ratio in ratios:
            for seed in range(5):
                cfg = ScopeV2Config(
                    num_nodes=500, iterations=60, beta=2.0,
                    attacker_type=at, defector_ratio=ratio,
                    sleeper_step=10, sleeper_deg=10, seed=seed,
                )
                sim = ScopeV2Simulator(cfg)
                sim.run()
                iso = sim.isolation_metrics()
                tp = sim.throughput_history[-1]
                cb = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 3000)
                tm = sim.topology_metrics()
                rows.append({
                    "variant": "SCOPE-v2", "attacker": at, "ratio_pct": int(round(ratio * 100)), "seed": seed,
                    "fpr_pct": iso["fpr_pct"],
                    "fnr_honest_link_pct": iso["fnr_honest_link_pct"],
                    "fnr_total_deg_pct": iso["fnr_total_deg_pct"],
                    "mal_honest_deg": iso["mal_honest_deg"],
                    "mal_total_deg": iso["mal_total_deg"],
                    "tti": iso["tti"],
                    "max_deg": tm["max_deg"],
                    "goodput_ratio": round(tp["goodput_ratio"], 4),
                    "drop_mal_rate": round(tp["drop_mal_rate"], 4),
                    "drop_cong_rate": round(tp["drop_cong_rate"], 4),
                    "hub_mbps": round(tp["hub_mbps"], 4),
                    "leaf_mbps": round(tp["leaf_mbps"], 4),
                    "mal_mbps": round(tp["mal_mbps"], 4),
                    "jain_honest": round(tp["jain_honest"], 4),
                    "cb_ssr": cb["ssr_pct"], "cb_hops": cb["avg_hops"], "cb_msgs": cb["msgs_per_query"],
                })
        print(f"  [SCOPE-v2] {at} done", flush=True)

    # Head-to-head v1-style baseline at 20% malicious across all 4 attackers (5 seeds)
    v1_rows = []
    for at in attackers:
        for seed in range(5):
            cfg = ScopeV2Config(
                num_nodes=500, iterations=60, beta=2.0,
                eta=0.0, enable_bilateral=False, enable_min_degree_guard=False,
                enable_degree_crosscheck=False, enable_lie_detection=False, enable_quarantine=False,
                use_ego_bc=False, use_global_bc=True,
                attacker_type=at, defector_ratio=0.20,
                sleeper_step=10, sleeper_deg=10, seed=seed,
            )
            sim = ScopeV2Simulator(cfg)
            sim.run()
            iso = sim.isolation_metrics()
            tp = sim.throughput_history[-1]
            cb = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 3000)
            tm = sim.topology_metrics()
            v1_rows.append({
                "variant": "SCOPE-v1-Style", "attacker": at, "ratio_pct": 20, "seed": seed,
                "fpr_pct": iso["fpr_pct"],
                "fnr_honest_link_pct": iso["fnr_honest_link_pct"],
                "fnr_total_deg_pct": iso["fnr_total_deg_pct"],
                "mal_honest_deg": iso["mal_honest_deg"],
                "mal_total_deg": iso["mal_total_deg"],
                "tti": iso["tti"],
                "max_deg": tm["max_deg"],
                "goodput_ratio": round(tp["goodput_ratio"], 4),
                "drop_mal_rate": round(tp["drop_mal_rate"], 4),
                "drop_cong_rate": round(tp["drop_cong_rate"], 4),
                "hub_mbps": round(tp["hub_mbps"], 4),
                "leaf_mbps": round(tp["leaf_mbps"], 4),
                "mal_mbps": round(tp["mal_mbps"], 4),
                "jain_honest": round(tp["jain_honest"], 4),
                "cb_ssr": cb["ssr_pct"], "cb_hops": cb["avg_hops"], "cb_msgs": cb["msgs_per_query"],
            })
        print(f"  [SCOPE-v1-Style] {at} done", flush=True)

    all_rows = rows + v1_rows
    write_csv("exp3_adversarial_throughput.csv", all_rows)
    write_csv("exp3_adversarial_throughput_summary.csv",
              agg_rows(all_rows, ["variant", "attacker", "ratio_pct"], [
                  "fpr_pct", "fnr_honest_link_pct", "fnr_total_deg_pct",
                  "mal_honest_deg", "mal_total_deg", "tti", "max_deg",
                  "goodput_ratio", "drop_mal_rate", "hub_mbps", "leaf_mbps",
                  "mal_mbps", "jain_honest", "cb_ssr", "cb_hops", "cb_msgs"
              ]))


# =====================================================================
# EXP 4: Random 10% Churn vs Targeted Top-5% / Top-10% Hub Failures
# =====================================================================
def _gc_apl(G: nx.Graph):
    if len(G) == 0:
        return 0.0, 0.0
    gc = max(nx.connected_components(G), key=len)
    sub = G.subgraph(gc)
    apl = nx.average_shortest_path_length(sub) if len(sub) > 1 else 0.0
    return 100.0 * len(gc) / len(G), float(apl)


def run_exp4():
    print("\n=== EXP 4: Random Churn vs Targeted Hub Failures (N=500, 5 seeds) ===", flush=True)
    rows = []
    scenarios = [("random_10", "random", 0.10), ("top5_hubs", "top", 0.05), ("top10_hubs", "top", 0.10)]

    for sc_name, mode, frac in scenarios:
        for seed in range(5):
            rng = random.Random(seed + 4000)

            # --- SCOPE v2 ---
            cfg = ScopeV2Config(num_nodes=500, iterations=60, beta=2.0, seed=seed)
            sim = ScopeV2Simulator(cfg)
            sim.run()
            n_kill = int(500 * frac)
            if mode == "random":
                victims = rng.sample(list(sim.G.nodes()), n_kill)
            else:
                victims = [u for u, _ in sorted(sim.G.degree(), key=lambda kv: kv[1], reverse=True)[:n_kill]]
            sim.G.remove_nodes_from(victims)
            for v in victims:
                sim.ego_bc.pop(v, None)
                sim.memory.pop(v, None)
                sim.blacklist.pop(v, None)
            for u in sim.G.nodes():
                sim.memory[u] -= set(victims)
                sim.blacklist[u] -= set(victims)
                if u in sim.obs_neighbors:
                    for v in victims:
                        sim.obs_neighbors[u].pop(v, None)
            gc_imm, apl_imm = _gc_apl(sim.G)
            ssr_imm = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 4100)["ssr_pct"]

            # Self-heal for 10 OODA steps (record recovery at step 5 and step 10)
            for _ in range(5):
                sim.step_ooda()
            gc_5, apl_5 = _gc_apl(sim.G)
            ssr_5 = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 4100)["ssr_pct"]
            for _ in range(5):
                sim.step_ooda()
            gc_10, apl_10 = _gc_apl(sim.G)
            ssr_10 = sim.evaluate_search("core_bloom", num_queries=200, seed=seed + 4100)["ssr_pct"]
            rows.append({
                "scenario": sc_name, "protocol": "SCOPE-v2", "seed": seed,
                "gc_imm_pct": round(gc_imm, 2), "apl_imm": round(apl_imm, 3), "ssr_imm_pct": ssr_imm,
                "gc_r5_pct": round(gc_5, 2), "apl_r5": round(apl_5, 3), "ssr_r5_pct": ssr_5,
                "gc_r10_pct": round(gc_10, 2), "apl_r10": round(apl_10, 3), "ssr_r10_pct": ssr_10,
            })

            # --- BA+Greedy (static, no self-healing) ---
            G_ba = nx.barabasi_albert_graph(500, 2, seed=seed)
            if mode == "random":
                v_ba = rng.sample(list(G_ba.nodes()), n_kill)
            else:
                v_ba = [u for u, _ in sorted(G_ba.degree(), key=lambda kv: kv[1], reverse=True)[:n_kill]]
            G_ba.remove_nodes_from(v_ba)
            gc_b, apl_b = _gc_apl(G_ba)
            ssr_b = eval_ba_greedy(G_override=G_ba, ttl=20, num_queries=200, seed=seed + 4100)["ssr_pct"]
            rows.append({
                "scenario": sc_name, "protocol": "BA+Greedy", "seed": seed,
                "gc_imm_pct": round(gc_b, 2), "apl_imm": round(apl_b, 3), "ssr_imm_pct": ssr_b,
                "gc_r5_pct": round(gc_b, 2), "apl_r5": round(apl_b, 3), "ssr_r5_pct": ssr_b,
                "gc_r10_pct": round(gc_b, 2), "apl_r10": round(apl_b, 3), "ssr_r10_pct": ssr_b,
            })

            # --- GIA (static snapshot after kill) ---
            G_gia, caps, _ = build_gia_overlay(500, 4, seed)
            if mode == "random":
                v_gia = rng.sample(list(G_gia.nodes()), n_kill)
            else:
                v_gia = [u for u, _ in sorted(G_gia.degree(), key=lambda kv: kv[1], reverse=True)[:n_kill]]
            G_gia.remove_nodes_from(v_gia)
            gc_g, apl_g = _gc_apl(G_gia)
            ssr_g = eval_gia_search(G_gia, caps, ttl=20, num_queries=200, seed=seed + 4100)["ssr_pct"]
            rows.append({
                "scenario": sc_name, "protocol": "GIA", "seed": seed,
                "gc_imm_pct": round(gc_g, 2), "apl_imm": round(apl_g, 3), "ssr_imm_pct": ssr_g,
                "gc_r5_pct": round(gc_g, 2), "apl_r5": round(apl_g, 3), "ssr_r5_pct": ssr_g,
                "gc_r10_pct": round(gc_g, 2), "apl_r10": round(apl_g, 3), "ssr_r10_pct": ssr_g,
            })

            # --- Chord DHT (stale fingers immediately -> stabilized after rebuild) ---
            ch = ChordDHT(500, seed=seed)
            G_ch = ch.to_graph()
            if mode == "random":
                v_ch = rng.sample(list(ch.alive), n_kill)
            else:
                v_ch = [u for u, _ in sorted(G_ch.degree(), key=lambda kv: kv[1], reverse=True)[:n_kill]]
            dead_s = set(v_ch)
            G_ch_k = G_ch.copy()
            G_ch_k.remove_nodes_from(dead_s)
            gc_c, apl_c = _gc_apl(G_ch_k)
            ssr_c_imm = ch.eval_search(ttl=20, num_queries=200, dead=dead_s, seed=seed + 4100)["ssr_pct"]
            ch.alive -= dead_s
            ch.rebuild_fingers()
            G_ch_r = ch.to_graph()
            gc_cr, apl_cr = _gc_apl(G_ch_r)
            ssr_c_rec = ch.eval_search(ttl=20, num_queries=200, seed=seed + 4100)["ssr_pct"]
            rows.append({
                "scenario": sc_name, "protocol": "Chord-DHT", "seed": seed,
                "gc_imm_pct": round(gc_c, 2), "apl_imm": round(apl_c, 3), "ssr_imm_pct": ssr_c_imm,
                "gc_r5_pct": round(gc_cr, 2), "apl_r5": round(apl_cr, 3), "ssr_r5_pct": ssr_c_rec,
                "gc_r10_pct": round(gc_cr, 2), "apl_r10": round(apl_cr, 3), "ssr_r10_pct": ssr_c_rec,
            })
        print(f"  scenario {sc_name} done", flush=True)

    write_csv("exp4_failures_churn.csv", rows)
    write_csv("exp4_failures_churn_summary.csv",
              agg_rows(rows, ["scenario", "protocol"], [
                  "gc_imm_pct", "apl_imm", "ssr_imm_pct",
                  "gc_r5_pct", "apl_r5", "ssr_r5_pct",
                  "gc_r10_pct", "apl_r10", "ssr_r10_pct"
              ]))


# =====================================================================
# EXP 5: Large-Scale Scaling (N = 1,000, 5,000, 10,000)
# =====================================================================
def run_exp5():
    print("\n=== EXP 5: Large-Scale Scaling (N=1,000, 5,000, 10,000) ===", flush=True)
    rows = []
    # 5 seeds at N=1000, 3 seeds at N=5000, 2 seeds at N=10000 (keeps total runtime reasonable!)
    plan = [(1000, 5, 60, 150), (5000, 3, 50, 100), (10000, 2, 50, 100)]
    for N, n_seeds, iters, n_q in plan:
        k_cap = exact_degree_ceiling(2.0, 2.0, 1.0, 0.5, 10)
        for seed in range(n_seeds):
            t0 = time.time()
            cfg = ScopeV2Config(num_nodes=N, iterations=iters, beta=2.0, seed=seed)
            sim = ScopeV2Simulator(cfg)
            # Sample initial APL for N>1000
            if N > 1000:
                srng = random.Random(seed)
                samp = srng.sample(list(sim.G.nodes()), 60)
                dists = []
                for u in samp:
                    dists.extend(nx.single_source_shortest_path_length(sim.G, u).values())
                init_apl = float(np.mean(dists))
            else:
                init_apl = float(nx.average_shortest_path_length(sim.G))

            sim.run()
            tm = sim.topology_metrics()
            cb = sim.evaluate_search("core_bloom", num_queries=n_q, seed=seed + 5000)
            elapsed = time.time() - t0
            gossip_swap_b = sim.ctrl_bytes / (N * iters)
            rows.append({
                "N": N, "iters": iters, "seed": seed,
                "init_apl": round(init_apl, 4),
                "final_apl": tm["apl"],
                "apl_red_pct": round(100.0 * (init_apl - tm["apl"]) / init_apl, 2),
                "cc": tm["cc"],
                "max_deg": tm["max_deg"], "k_cap": k_cap,
                "core_frac_pct": tm["core_frac_pct"],
                "assortativity": tm["assortativity"], "cp_rho": tm["cp_rho"],
                "honest_iso_final": sim.honest_iso_history[-1],
                "cb_ssr": cb["ssr_pct"], "cb_hops": cb["avg_hops"], "cb_msgs": cb["msgs_per_query"],
                "gossip_swap_b": round(gossip_swap_b, 2),
                "bloom_epoch_b": cb["bloom_sync_bytes_per_node"],
                "runtime_s": round(elapsed, 2),
                "peak_rss_mib": round(peak_rss_mib(), 1),
            })
            print(f"  N={N} seed={seed}: {elapsed:.2f}s rss={peak_rss_mib():.1f}MiB maxd={tm['max_deg']}/{k_cap} apl={tm['apl']:.2f} r={tm['assortativity']:.3f} cp={tm['cp_rho']:.3f} CB={cb['ssr_pct']}%({cb['avg_hops']:.2f}h) bs={cb['bloom_sync_bytes_per_node']}B", flush=True)

    write_csv("exp5_large_scale.csv", rows)
    write_csv("exp5_large_scale_summary.csv",
              agg_rows(rows, ["N", "iters", "k_cap"], [
                  "init_apl", "final_apl", "apl_red_pct", "cc", "max_deg", "core_frac_pct",
                  "assortativity", "cp_rho", "honest_iso_final", "cb_ssr", "cb_hops", "cb_msgs",
                  "gossip_swap_b", "bloom_epoch_b", "runtime_s", "peak_rss_mib"
              ]))


# =====================================================================
# EXP 6: Exact Potential Subgame Verification (Theorem 1)
# =====================================================================
def run_exp6():
    print("\n=== EXP 6: Exact Potential Subgame Verification (N=100, 5 seeds) ===", flush=True)
    rows = []
    for seed in range(5):
        res = run_symmetric_potential_subgame(
            num_nodes=100, iterations=1000, seed=seed,
            alpha=2.0, beta=2.0, gamma=1.0, k0=10
        )
        rows.append(res)
        print(f"  seed={seed}: moves={res['moves']} decreases={res['decreases']} phi={res['phi_initial']}->{res['phi_final']} maxd={res['max_deg']}", flush=True)
    write_csv("exp6_potential_subgame.csv", rows)


if __name__ == "__main__":
    t_all = time.time()
    which = set(sys.argv[1:]) if len(sys.argv) > 1 else {"1", "2", "3", "4", "5", "6"}
    if "1" in which:
        run_exp1()
    if "2" in which:
        run_exp2()
    if "3" in which:
        run_exp3()
    if "4" in which:
        run_exp4()
    if "5" in which:
        run_exp5()
    if "6" in which:
        run_exp6()
    print(f"\nALL SELECTED EXPERIMENTS FINISHED in {time.time() - t_all:.1f}s", flush=True)
