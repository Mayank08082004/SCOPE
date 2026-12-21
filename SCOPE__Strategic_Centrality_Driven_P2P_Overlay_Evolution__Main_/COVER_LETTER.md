# COVER LETTER FOR SUBMISSION TO IEEE/ACM TRANSACTIONS ON NETWORKING

**Date:** December 21, 2026  
**To:** Editor-in-Chief  
**Journal:** *IEEE/ACM Transactions on Networking*  
**Manuscript Title:** SCOPE: A Strategic Centrality-Driven Topology Optimization Framework for Adaptive Peer-to-Peer Network Evolution  

**Corresponding Author:**  
Mayank Chauhan  
Department of Computer Engineering, Sardar Patel Institute of Technology, Mumbai 400058, Maharashtra, India  
Email: mayank.chauhan23@spit.ac.in  

---

### Cover Letter Text (Copy-Paste Ready for IEEE Author Portal)

Dear Editor-in-Chief and Editorial Board Members,

We are pleased to submit our original research manuscript titled **"SCOPE: A Strategic Centrality-Driven Topology Optimization Framework for Adaptive Peer-to-Peer Network Evolution"** for consideration as a regular paper in *IEEE/ACM Transactions on Networking*.

#### Motivation and Core Contributions
Unstructured peer-to-peer (P2P) overlays typically rely on random or heuristic neighbor selection, forcing a trade-off among flooding overhead, walk latency, hub collapse, and free-riding. This manuscript presents **SCOPE**, an oracle-free decentralized topology optimization framework in which each peer executes an asynchronous Observe–Orient–Decide–Act (OODA) control loop over bounded memory ($|M_i| \le 100$).

The primary scientific and empirical contributions are:
1. **Oracle-Free Local Betweenness and Component Necessity:** Replacing global betweenness calculations with Everett–Borgatti one-hop egocentric betweenness computed solely from gossiped neighbor lists achieves Spearman $\rho_s = 0.956 \pm 0.024$ ($N=500$, 10 seeds) and $0.972 \pm 0.023$ ($N=300$) against global betweenness, matching or outperforming oracle-assisted wiring.
2. **Exact Potential Subgame and Adversary-Proof Degree Ceiling:** We formalize an exact potential symmetric edge-formation subgame $\Phi(G)$ verified empirically with zero potential decreases across 4,347 accepted moves ($N=100$, 5 seeds), distinguish it clearly from quasi-static asymmetric termination (93.7–94.3% zero-regret nodes at step 80), and prove an unconditional convex-cost degree ceiling ($k_{\max}^* = 49, 37, 30$ for $\beta = 2.0, 2.5, 3.0$) that eliminates star collapse (0/15 violations vs. $k_{\max} = 257.4 \pm 24.6$ under unilateral rewiring).
3. **Comparison with Established P2P Protocols:** Paired with backtracking, one-hop tables, and a core-hub Bloom directory, *SCOPE-CoreBloom* reaches $88.2\% \pm 5.7\%$ search success at $N=500$ in 3.97 hops and 4.95 messages/query (316.0 B/node/iter control incl. amortized Bloom epoch)—cutting query traffic by 207.5× versus Gnutella flooding (TTL=5, 80.1% SSR), improving over GIA by +24.4 pp SSR at 2.28× fewer hops, and using 28.2% less steady-state control traffic than Chord DHT (440.0 B/node/iter at 0% churn).
4. **Measured Forwarding Throughput, Adversarial Isolation, and Scaling:** Using actual byte-budgeted forwarding with direct optimistic Beta-EWMA reputation ($\eta=2.0$), handshake cross-checking, and quarantine (0.00–0.05% honest FPR), SCOPE sustains 83.98–99.90% goodput under 20% malicious peers, raises *CoreBloom* SSR to 91.1–95.0%, and cuts Sybil-to-honest degree 262× (7.87 → 0.03, TTI = 9.8). Across $N = 1{,}000\text{--}10{,}000$, gossip+swap control overhead stays flat (302.4–309.9 B/node/iter), degrees remain $\le 41 \le 49$, and runs complete in 52.1 s within 465.6 MiB RSS.

#### Transparent Scope and Limitations
We explicitly document three operational boundaries in the manuscript:
- **Targeted Hub Decapitation:** Under random 10% churn, SCOPE self-heals to 90.4% giant component and 80.9% SSR (exceeding static BA+Greedy and GIA). Killing the top 5% or 10% highest-degree hubs, however, deletes much or all of the ≈9.4% core, dropping GC to 16.2% (healing to 43.5%) and 1.4% (9.6%), respectively, below GIA and degree-regular Chord.
- **All-to-All Core-Bloom Scaling:** While gossip+swap control stays constant across $N$, core-Bloom epoch sync grows linearly with core size (294.7 → 2,669.7 B/node/epoch at $N=1\text{k}\to 10\text{k}$), motivating hierarchical summary trees beyond $N \approx 10^4$.
- **Container Prototype Version:** The 75–150 Docker TCP benchmark (3.56–4.70% CPU, 36.3–44.8 MB RAM, 0.38–0.75 s recovery after 10% kills) reflects our earlier tracker-assisted single-host container stack; multi-host WAN deployment of the v2 ego-BC and CoreBloom runtime is designated as immediate future work.

#### Author Declarations
- **Originality & Approval:** This manuscript is original, unpublished, not under consideration elsewhere, and approved by all five authors (Mayank Chauhan, Samarth Dave, Miwa Dharod, Sheetal Chaudhari, and Renuka Pawar).
- **Conflicts of Interest:** None declared.
- **Data and Code Availability:** Source code (`src/scope_v2.py`), baselines, scripts, Docker files, and CSV datasets are publicly available at https://github.com/Mayank08082004/SCOPE. Complete proofs, full 4-ratio adversarial tables, extended diagrams, and archived v1 baseline sweeps appear in the Supplemental Material.

Thank you very much for your time and consideration.

Sincerely,  
**Mayank Chauhan** (Corresponding Author)  
Department of Computer Engineering, Sardar Patel Institute of Technology, Mumbai 400058, Maharashtra, India  
Email: mayank.chauhan23@spit.ac.in  
