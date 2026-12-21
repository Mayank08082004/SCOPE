"""
SCOPE — Large-Scale Network Simulation Benchmark Runner (N > 500)
==================================================================
Reproducible multi-seed benchmark using the unmodified Section 5 model
(`src.simulation.run_simulation_parameterized` and `src.config` parameters).

Measures exact wall-clock runtime, process peak RSS memory (MiB on macOS,
converted cleanly for Linux/macOS), and all topological, routing, incentive,
and core-periphery metrics across larger overlay sizes (e.g., N = 1,000,
5,000, and 10,000).

Usage:
    .venv/bin/python -m tests.large_scale_runner --nodes 1000 --seeds 5
    .venv/bin/python -m tests.large_scale_runner --nodes 1000 5000 10000 --seeds 5
"""

import argparse
import gc
import os
import platform
import resource
import sys
import time

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')
if hasattr(sys.stderr, 'reconfigure'):
    sys.stderr.reconfigure(encoding='utf-8')

import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from src.simulation import run_simulation_parameterized
from src.config import (
    ALPHA, BETA, GAMMA, BETWEENNESS_WEIGHT, DELTA_WEIGHT,
    ITERATIONS, INITIAL_DEGREE, REWIRING_PROB, DEFECTOR_RATIO,
    QUERY_TTL, NUM_SEARCH_QUERIES,
)

CP_FIT_THRESHOLD = 0.15


def get_peak_rss_mb():
    """Return process peak resident set size in MiB."""
    ru = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    if platform.system() == 'Darwin':
        return ru / (1024.0 * 1024.0)
    return ru / 1024.0


def run_benchmark(node_counts, seeds, iterations, out_dir, tag=None):
    os.makedirs(out_dir, exist_ok=True)

    print("=" * 70)
    print("SCOPE Large-Scale Simulation Benchmark (Unmodified Section 5 Engine)")
    print(f"Python {platform.python_version()} on {platform.platform()}")
    print(
        f"Params: alpha={ALPHA}, beta={BETA}, gamma={GAMMA}, "
        f"omega_B={BETWEENNESS_WEIGHT}, delta={DELTA_WEIGHT}, "
        f"d0={INITIAL_DEGREE}, rho={REWIRING_PROB}, defector={DEFECTOR_RATIO}, "
        f"iters={iterations}, TTL={QUERY_TTL}, max_queries={min(NUM_SEARCH_QUERIES, 50)}"
    )
    print(f"Nodes: {node_counts} | Seeds: {seeds}")
    print("=" * 70)

    # Warm up Numba JIT outside timed experiment runs
    t_warm = time.perf_counter()
    _ = run_simulation_parameterized(num_nodes=50, seed=0, iterations=3, verbose=False)
    print(f"Numba JIT warm-up complete in {time.perf_counter() - t_warm:.2f}s\n")

    rows = []
    for num_nodes in node_counts:
        for seed in seeds:
            gc.collect()
            t0 = time.perf_counter()
            res = run_simulation_parameterized(
                alpha=ALPHA,
                beta=BETA,
                gamma=GAMMA,
                bw_weight=BETWEENNESS_WEIGHT,
                delta=DELTA_WEIGHT,
                num_nodes=num_nodes,
                seed=seed,
                iterations=iterations,
                verbose=False,
            )
            elapsed_s = time.perf_counter() - t0
            peak_rss_mb = get_peak_rss_mb()

            row = {
                'num_nodes': num_nodes,
                'seed': seed,
                'iterations': iterations,
                'runtime_s': round(elapsed_s, 3),
                'peak_rss_mb': round(peak_rss_mb, 2),
                'initial_apl': res['initial_apl'],
                'final_apl': res['final_apl'],
                'apl_reduction_pct': res['apl_reduction_pct'],
                'initial_clustering': res['initial_clustering'],
                'final_clustering': res['final_clustering'],
                'initial_search_hops': res['initial_search_hops'],
                'final_search_hops': res['final_search_hops'],
                'initial_search_success_pct': res['initial_search_success_pct'],
                'search_success_pct': res['search_success_pct'],
                'search_hop_reduction_pct': res['search_hop_reduction_pct'],
                'avg_bw_hub': res['avg_bw_hub'],
                'avg_bw_leaf': res['avg_bw_leaf'],
                'bw_multiplier': res['bw_multiplier'],
                'core_size': res['core_size'],
                'core_fraction': res['core_fraction'],
                'assortativity': res['assortativity'],
                'cp_fit_score': res['cp_fit_score'],
                'cp_emerged': bool(res['cp_fit_score'] > CP_FIT_THRESHOLD and res['core_size'] > 0),
            }
            rows.append(row)
            print(
                f"[N={num_nodes} | seed={seed}] time={elapsed_s:.2f}s | RSS={peak_rss_mb:.1f} MB | "
                f"APL={res['initial_apl']:.2f}->{res['final_apl']:.2f} ({res['apl_reduction_pct']:.1f}%) | "
                f"CC={res['final_clustering']:.4f} | Hops={res['final_search_hops']:.2f} | "
                f"SSR={res['search_success_pct']:.1f}% | |C|={res['core_size']} ({res['core_fraction']*100:.2f}%) | "
                f"r={res['assortativity']:.4f} | rho={res['cp_fit_score']:.4f}",
                flush=True,
            )

    df = pd.DataFrame(rows)
    suffix = f"_{tag}" if tag else ""
    raw_csv = os.path.join(out_dir, f"large_scale_results{suffix}.csv")
    df.to_csv(raw_csv, index=False)

    summary_rows = []
    metric_cols = [
        'runtime_s', 'peak_rss_mb', 'initial_apl', 'final_apl', 'apl_reduction_pct',
        'initial_clustering', 'final_clustering', 'initial_search_hops', 'final_search_hops',
        'initial_search_success_pct', 'search_success_pct', 'search_hop_reduction_pct',
        'avg_bw_hub', 'avg_bw_leaf', 'bw_multiplier', 'core_size', 'core_fraction',
        'assortativity', 'cp_fit_score',
    ]
    for n_val, grp in df.groupby('num_nodes'):
        srow = {
            'num_nodes': int(n_val),
            'num_seeds': int(len(grp)),
            'iterations': int(iterations),
            'emergence_frequency_pct': round(float(grp['cp_emerged'].mean() * 100.0), 2),
        }
        for col in metric_cols:
            srow[f"{col}_mean"] = float(grp[col].mean())
            srow[f"{col}_std"] = float(grp[col].std(ddof=1)) if len(grp) > 1 else 0.0
        srow['peak_rss_max_mb'] = float(grp['peak_rss_mb'].max())
        summary_rows.append(srow)

    summary_df = pd.DataFrame(summary_rows)
    summary_csv = os.path.join(out_dir, f"large_scale_summary{suffix}.csv")
    summary_df.to_csv(summary_csv, index=False)
    print(f"\nSaved raw results -> {raw_csv}")
    print(f"Saved summary     -> {summary_csv}")
    return df, summary_df


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='SCOPE Large-Scale Simulation Runner')
    parser.add_argument('--nodes', type=int, nargs='+', default=[1000, 5000, 10000])
    parser.add_argument('--seeds', type=int, default=5)
    parser.add_argument('--iterations', type=int, default=ITERATIONS)
    parser.add_argument('--out-dir', default='results')
    parser.add_argument('--tag', default=None)
    args = parser.parse_args()

    run_benchmark(
        node_counts=args.nodes,
        seeds=list(range(args.seeds)),
        iterations=args.iterations,
        out_dir=args.out_dir,
        tag=args.tag,
    )
