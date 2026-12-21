"""
Generate Publication-Grade IEEE/ACM ToN Vector PDF Figures for SCOPE v2
========================================================================
Reads ONLY real CSV summaries from results/v2/ and saves vector PDFs to
SCOPE__Strategic_Centrality_Driven_P2P_Overlay_Evolution__Main_/figures/.
No hardcoded 'Fig X' titles inside the plots so captions stay consistent.
"""

import os
os.environ.setdefault("MPLCONFIGDIR", "/tmp/mpl_scope_v2")

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RES_DIR = os.path.join(ROOT, "results", "v2")
FIG_DIR = os.path.join(
    ROOT, "SCOPE__Strategic_Centrality_Driven_P2P_Overlay_Evolution__Main_", "figures"
)
os.makedirs(FIG_DIR, exist_ok=True)

# Clean IEEE Transactions typography & colorblind-safe Okabe-Ito palette
plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["Times New Roman", "Times", "DejaVu Serif"],
    "font.size": 8.0,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8.0,
    "xtick.labelsize": 7.2,
    "ytick.labelsize": 7.2,
    "legend.fontsize": 6.8,
    "axes.linewidth": 0.65,
    "grid.linewidth": 0.45,
    "grid.alpha": 0.35,
    "lines.linewidth": 1.35,
    "pdf.fonttype": 42,
    "ps.fonttype": 42,
})

BLUE = "#0072B2"
ORANGE = "#D55E00"
GREEN = "#009E73"
PURPLE = "#CC79A7"
AMBER = "#E69F00"
SKY = "#56B4E9"
GRAY = "#555555"
BLACK = "#1A1A1A"


def plot_fig_convergence_egobc():
    traj = pd.read_csv(os.path.join(RES_DIR, "exp1_convergence_traj_summary.csv"))
    beta = pd.read_csv(os.path.join(RES_DIR, "exp1_beta_ceiling_summary.csv"))
    abl = pd.read_csv(os.path.join(RES_DIR, "exp1_ablation_summary.csv"))
    corr = pd.read_csv(os.path.join(RES_DIR, "exp1_egobc_spearman_summary.csv"))

    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.25))

    # (a) Convergence swaps/iter
    ax = axes[0]
    x = traj["step"].values
    m = traj["swaps_mean"].values
    s = traj["swaps_std"].values
    ax.plot(x, m, color=BLUE, label="Accepted swaps")
    ax.fill_between(x, np.maximum(0, m - s), m + s, color=BLUE, alpha=0.18)
    ax.set_xlabel("OODA Iteration")
    ax.set_ylabel("Swaps per Iteration")
    ax.set_title("(a) Convergence (N=500, 10 seeds)")
    ax.set_xlim(1, 80)
    ax.set_ylim(bottom=0)
    ax.grid(True, linestyle="--")
    ax.legend(loc="upper right", frameon=True, edgecolor="#CCCCCC")

    # (b) Exact degree ceiling vs observed max_deg (+ v1 star collapse)
    ax = axes[1]
    labels = [f"β={b:.1f}" for b in beta["beta"].values] + ["v1\n(unilat.)"]
    obs = list(beta["peak_max_deg_mean"].values)
    obs_err = list(beta["peak_max_deg_std"].values)
    v1_row = abl[abl["variant"] == "SCOPE-v1-Unilateral"].iloc[0]
    obs.append(v1_row["max_deg_mean"])
    obs_err.append(v1_row["max_deg_std"])
    xp = np.arange(len(labels))
    bar_colors = [BLUE, BLUE, BLUE, ORANGE]
    ax.bar(xp, obs, width=0.55, yerr=obs_err, capsize=2.5, color=bar_colors, edgecolor=BLACK, linewidth=0.5, label="Observed max degree")
    # Plot theoretical k_cap markers for beta=2.0, 2.5, 3.0
    ax.scatter(xp[:3], beta["k_cap"].values, marker="_", s=260, linewidths=2.0, color=GREEN, zorder=5, label=r"Bound $k_{\max}^*$")
    for i, kc in enumerate(beta["k_cap"].values):
        ax.text(i, kc + 6, f"{int(kc)}", ha="center", va="bottom", fontsize=6.5, color=GREEN, fontweight="bold")
    ax.text(3, v1_row["max_deg_mean"] + v1_row["max_deg_std"] + 6, f"{v1_row['max_deg_mean']:.0f}", ha="center", va="bottom", fontsize=6.5, color=ORANGE, fontweight="bold")
    ax.set_xticks(xp)
    ax.set_xticklabels(labels)
    ax.set_ylabel("Peak Node Degree")
    ax.set_title("(b) Degree Ceiling vs. Star Collapse")
    ax.set_ylim(0, 315)
    ax.grid(True, axis="y", linestyle="--")
    ax.legend(loc="upper left", frameon=True, edgecolor="#CCCCCC")

    # (c) Local 1-hop ego-BC vs global-BC Spearman
    ax = axes[2]
    for N, col, mk in [(300, GREEN, "o"), (500, BLUE, "s")]:
        sub = corr[corr["N"] == N].sort_values("step")
        ax.errorbar(
            sub["step"], sub["spearman_rho_mean"], yerr=sub["spearman_rho_std"],
            color=col, marker=mk, markersize=3.5, capsize=2.2, label=f"N={N} (10 seeds)"
        )
    ax.axhline(0.95, color=GRAY, linestyle=":", linewidth=0.9, label="ρ = 0.95")
    ax.set_xlabel("OODA Iteration")
    ax.set_ylabel("Spearman ρ (Ego vs. Global BC)")
    ax.set_title("(c) Local Ego-BC Fidelity")
    ax.set_xlim(-2, 82)
    ax.set_ylim(0.10, 1.05)
    ax.grid(True, linestyle="--")
    ax.legend(loc="lower right", frameon=True, edgecolor="#CCCCCC")

    plt.tight_layout(w_pad=1.1)
    out = os.path.join(FIG_DIR, "v2_fig_convergence_egobc.pdf")
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(f"  [saved] {out}")


def plot_fig_p2p_comparison():
    df = pd.read_csv(os.path.join(RES_DIR, "exp2_p2p_protocols_summary.csv"))

    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.40), gridspec_kw={"width_ratios": [1.15, 1.0]})

    # (a) Pareto: SSR vs Msgs/Query (log scale)
    ax = axes[0]
    style = {
        "SCOPE-CoreBloom": (BLUE, "*", 115, (8, -12)),
        "SCOPE-BT+1hop": (SKY, "s", 45, (8, 4)),
        "SCOPE-Greedy": (GREEN, "^", 45, (-54, 4)),
        "Chord DHT (Stoica 2001)": (BLACK, "D", 42, (8, 3)),
        "GIA (Chawathe 2003)": (AMBER, "o", 42, (8, -5)),
        "BA+Greedy": (PURPLE, "v", 42, (8, -5)),
        "Gnutella-Flood (TTL=3)": (ORANGE, "P", 48, (-16, 8)),
        "Gnutella-Flood (TTL=5)": (ORANGE, "X", 50, (-56, -13)),
        "RW-1 (TTL=20)": (GRAY, "<", 42, (7, 0)),
        "RW-4 (TTL=20)": (GRAY, ">", 42, (-26, 8)),
    }
    short = {
        "SCOPE-CoreBloom": "SCOPE-CoreBloom",
        "SCOPE-BT+1hop": "SCOPE-BT+1hop",
        "SCOPE-Greedy": "SCOPE-Greedy",
        "Chord DHT (Stoica 2001)": "Chord DHT",
        "GIA (Chawathe 2003)": "GIA",
        "BA+Greedy": "BA+Greedy",
        "Gnutella-Flood (TTL=3)": "Flood TTL=3",
        "Gnutella-Flood (TTL=5)": "Flood TTL=5",
        "RW-1 (TTL=20)": "RW-1",
        "RW-4 (TTL=20)": "RW-4",
    }
    for _, row in df.iterrows():
        p = row["protocol"]
        col, mk, sz, offs = style.get(p, (GRAY, "o", 35, (4, 4)))
        ax.scatter(row["msgs_per_query_mean"], row["ssr_pct_mean"], c=col, marker=mk, s=sz,
                   edgecolors=BLACK, linewidths=0.45, zorder=4)
        ax.annotate(short[p], (row["msgs_per_query_mean"], row["ssr_pct_mean"]),
                    xytext=offs, textcoords="offset points", fontsize=6.2, color=BLACK)
    ax.set_xscale("log")
    ax.set_xlabel("Messages per Query (log scale)")
    ax.set_ylabel("Search Success Rate (%)")
    ax.set_title("(a) Lookup Efficiency Pareto (N=500, TTL=20)")
    ax.set_xlim(2.5, 2200)
    ax.set_ylim(-2, 110)
    ax.grid(True, which="both", linestyle="--")

    # (b) Control Bytes / Node / Iter
    ax = axes[1]
    order = [
        "BA+Greedy",
        "Gnutella-Flood (TTL=3)",
        "RW-1 (TTL=20)",
        "GIA (Chawathe 2003)",
        "SCOPE-BT+1hop",
        "SCOPE-CoreBloom",
        "Chord DHT (Stoica 2001)",
    ]
    sub = df.set_index("protocol").loc[order]
    yp = np.arange(len(order))
    ylabels = ["BA+Greedy", "Gnutella\n(TTL=3/5)", "RW-1 / RW-4", "GIA", "SCOPE\nBT+1hop", "SCOPE\nCoreBloom", "Chord DHT\n(0% churn)"]
    cols = [PURPLE, ORANGE, GRAY, AMBER, SKY, BLUE, BLACK]
    vals = sub["ctrl_bytes_per_node_iter_mean"].values
    errs = sub["ctrl_bytes_per_node_iter_std"].values
    ax.barh(yp, vals, xerr=errs, height=0.62, color=cols, edgecolor=BLACK, linewidth=0.45, capsize=2)
    for i, (v, e) in enumerate(zip(vals, errs)):
        ax.text(v + e + 8, i, f"{v:.0f} B", va="center", ha="left", fontsize=6.3, color=BLACK)
    ax.set_yticks(yp)
    ax.set_yticklabels(ylabels, fontsize=6.6)
    ax.set_xlabel("Control Bytes / Node / Iteration")
    ax.set_title("(b) Steady-State Maintenance Overhead")
    ax.set_xlim(0, 540)
    ax.grid(True, axis="x", linestyle="--")

    plt.tight_layout(w_pad=1.2)
    out = os.path.join(FIG_DIR, "v2_fig_p2p_comparison.pdf")
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(f"  [saved] {out}")


def plot_fig_adversarial_throughput():
    df = pd.read_csv(os.path.join(RES_DIR, "exp3_adversarial_throughput_summary.csv"))
    v2 = df[df["variant"] == "SCOPE-v2"]
    v1_20 = df[(df["variant"] == "SCOPE-v1-Style") & (df["ratio_pct"] == 20)]
    v2_20 = df[(df["variant"] == "SCOPE-v2") & (df["ratio_pct"] == 20)]

    attackers = ["naive_liar", "intermittent_dropper", "colluding_sybil", "sleeper"]
    alabels = {"naive_liar": "Naive Liar", "intermittent_dropper": "Dropper (50%)",
               "colluding_sybil": "Colluding Sybil", "sleeper": "Sleeper"}
    acol = {"naive_liar": ORANGE, "intermittent_dropper": AMBER,
            "colluding_sybil": PURPLE, "sleeper": BLUE}
    amk = {"naive_liar": "o", "intermittent_dropper": "s",
           "colluding_sybil": "^", "sleeper": "D"}

    fig, axes = plt.subplots(1, 3, figsize=(7.16, 2.32))

    # (a) Mean malicious-to-honest degree vs malicious ratio
    ax = axes[0]
    for at in attackers:
        sub = v2[v2["attacker"] == at].sort_values("ratio_pct")
        ax.errorbar(sub["ratio_pct"], sub["mal_honest_deg_mean"], yerr=sub["mal_honest_deg_std"],
                    color=acol[at], marker=amk[at], markersize=3.5, capsize=2, label=alabels[at])
    ax.set_xlabel("Malicious Peer Ratio (%)")
    ax.set_ylabel("Mean Malicious–Honest Degree")
    ax.set_title("(a) Attacker Exposure (SCOPE v2)")
    ax.set_xticks([5, 10, 20, 30])
    ax.set_ylim(0, 1.78)
    ax.grid(True, linestyle="--")
    ax.legend(loc="center right", bbox_to_anchor=(0.99, 0.56), fontsize=5.9, frameon=True, edgecolor="#CCCCCC")

    # (b) v2 vs v1-style FNR (honest-linked) at 20% malicious
    ax = axes[1]
    xp = np.arange(len(attackers))
    w = 0.36
    s1 = v1_20.set_index("attacker").loc[attackers]
    s2 = v2_20.set_index("attacker").loc[attackers]
    ax.bar(xp - w / 2, s1["fnr_honest_link_pct_mean"], width=w, yerr=s1["fnr_honest_link_pct_std"],
           color=ORANGE, edgecolor=BLACK, linewidth=0.45, capsize=2, label="v1-style")
    ax.bar(xp + w / 2, s2["fnr_honest_link_pct_mean"], width=w, yerr=s2["fnr_honest_link_pct_std"],
           color=BLUE, edgecolor=BLACK, linewidth=0.45, capsize=2, label="SCOPE v2")
    ax.set_xticks(xp)
    ax.set_xticklabels(["Liars", "Drop.", "Sybil", "Sleep."], fontsize=6.8)
    ax.set_ylabel("Honest-Link FNR (%)")
    ax.set_title("(b) Isolation at 20% Malicious")
    ax.set_ylim(0, 118)
    ax.grid(True, axis="y", linestyle="--")
    ax.legend(loc="upper left", fontsize=6.2, frameon=True, edgecolor="#CCCCCC")

    # (c) Actual delivered forwarding throughput (Mbps) at 20% malicious
    ax = axes[2]
    w3 = 0.25
    ax.bar(xp - w3, s2["hub_mbps_mean"], width=w3, yerr=s2["hub_mbps_std"],
           color=BLUE, edgecolor=BLACK, linewidth=0.4, capsize=1.5, label="Honest hub")
    ax.bar(xp, s2["leaf_mbps_mean"], width=w3, yerr=s2["leaf_mbps_std"],
           color=GREEN, edgecolor=BLACK, linewidth=0.4, capsize=1.5, label="Honest leaf")
    ax.bar(xp + w3, s2["mal_mbps_mean"], width=w3, yerr=s2["mal_mbps_std"],
           color=ORANGE, edgecolor=BLACK, linewidth=0.4, capsize=1.5, label="Malicious")
    ax.set_xticks(xp)
    ax.set_xticklabels(["Liars", "Drop.", "Sybil", "Sleep."], fontsize=6.8)
    ax.set_ylabel("Delivered Throughput (Mbps)")
    ax.set_title("(c) Measured Goodput (20% Mal.)")
    ax.set_ylim(0, 4.95)
    ax.grid(True, axis="y", linestyle="--")
    ax.legend(loc="upper left", ncol=2, fontsize=5.6, frameon=True, edgecolor="#CCCCCC")

    plt.tight_layout(w_pad=1.0)
    out = os.path.join(FIG_DIR, "v2_fig_adversarial_throughput.pdf")
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(f"  [saved] {out}")


def plot_fig_hub_failures():
    df = pd.read_csv(os.path.join(RES_DIR, "exp4_failures_churn_summary.csv"))
    scenarios = ["random_10", "top5_hubs", "top10_hubs"]
    slabels = ["Random 10%\nChurn", "Targeted\nTop-5% Hubs", "Targeted\nTop-10% Hubs"]
    protos = ["SCOPE-v2", "BA+Greedy", "GIA", "Chord-DHT"]
    pcol = {"SCOPE-v2": BLUE, "BA+Greedy": PURPLE, "GIA": AMBER, "Chord-DHT": BLACK}
    plab = {"SCOPE-v2": "SCOPE v2 (after 10 steps)", "BA+Greedy": "BA+Greedy (static)",
            "GIA": "GIA (snapshot)", "Chord-DHT": "Chord (stabilized)"}

    fig, axes = plt.subplots(1, 2, figsize=(7.16, 2.35))
    xp = np.arange(len(scenarios))
    w = 0.19

    # (a) Giant Component % (hatched bar = immediate, solid = recovered/after 10 steps)
    ax = axes[0]
    for i, p in enumerate(protos):
        sub = df[df["protocol"] == p].set_index("scenario").loc[scenarios]
        offs = (i - 1.5) * w
        ax.bar(xp + offs, sub["gc_r10_pct_mean"], width=w, yerr=sub["gc_r10_pct_std"],
               color=pcol[p], edgecolor=BLACK, linewidth=0.45, capsize=1.5, label=plab[p])
    ax.set_xticks(xp)
    ax.set_xticklabels(slabels)
    ax.set_ylabel("Giant Component (%)")
    ax.set_title("(a) Structural Connectivity Post-Failure")
    ax.set_ylim(0, 114)
    ax.grid(True, axis="y", linestyle="--")

    # (b) SSR % immediate (faint) vs recovered (solid)
    ax = axes[1]
    for i, p in enumerate(protos):
        sub = df[df["protocol"] == p].set_index("scenario").loc[scenarios]
        offs = (i - 1.5) * w
        ax.bar(xp + offs, sub["ssr_r10_pct_mean"], width=w, yerr=sub["ssr_r10_pct_std"],
               color=pcol[p], edgecolor=BLACK, linewidth=0.45, capsize=1.5, label=plab[p])
        # Mark immediate post-kill SSR with white horizontal tick inside bar
        ax.scatter(xp + offs, sub["ssr_imm_pct_mean"], marker="_", s=40, linewidths=1.5, color="#FFFFFF", zorder=5)
    ax.set_xticks(xp)
    ax.set_xticklabels(slabels)
    ax.set_ylabel("Search Success Rate (%)")
    ax.set_title("(b) Lookup SSR Post-Failure (white tick = t=0)")
    ax.set_ylim(0, 114)
    ax.grid(True, axis="y", linestyle="--")

    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", bbox_to_anchor=(0.5, -0.06),
               ncol=4, fontsize=6.5, frameon=True, edgecolor="#CCCCCC")
    plt.tight_layout(w_pad=1.2, rect=[0, 0.05, 1, 1])
    out = os.path.join(FIG_DIR, "v2_fig_hub_failures.pdf")
    fig.savefig(out, bbox_inches="tight")
    plt.close(fig)
    print(f"  [saved] {out}")


if __name__ == "__main__":
    plot_fig_convergence_egobc()
    plot_fig_p2p_comparison()
    plot_fig_adversarial_throughput()
    plot_fig_hub_failures()
    print("ALL 4 V2 VECTOR PDF FIGURES GENERATED.")
