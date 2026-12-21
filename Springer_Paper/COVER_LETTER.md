# COVER LETTER FOR SUBMISSION TO SPRINGER NATURE CLUSTER COMPUTING

**Date:** October 30, 2026  
**To:** Prof. Yaser Jararweh, Editor-in-Chief  
**Journal:** *Cluster Computing: The Journal of Networks, Software Tools and Applications*, Springer Nature (ISSN: 1573-7543, Journal ID: 10586)  
**Manuscript Title:** SCOPE: A Strategic Centrality-Driven Framework for Adaptive Peer-to-Peer Network Evolution  

**Corresponding Author:**  
Mayank Chauhan  
Department of Computer Engineering, Sardar Patel Institute of Technology, Mumbai 400058, India  
Email: mayank.chauhan23@spit.ac.in  

---

### Cover Letter Text (Copy-Paste Ready for Editorial Manager)

Dear Prof. Yaser Jararweh and Editorial Board Members,

We are pleased to submit our original research manuscript titled **"SCOPE: A Strategic Centrality-Driven Framework for Adaptive Peer-to-Peer Network Evolution"** for consideration for publication as a regular research article in *Cluster Computing: The Journal of Networks, Software Tools and Applications*.

#### Background and Core Contributions
Traditional unstructured Peer-to-Peer (P2P) systems, such as Gnutella and BitTorrent, rely on random link formation or ad-hoc local heuristics. Consequently, their overlay topologies are not deliberately engineered for routing efficiency or fault tolerance. Flooding-based search suffers from exponential message overhead, unguided random walks endure high lookup latency, and rational free-riders exploit collective bandwidth without penalty.

To address these foundational challenges, our manuscript introduces **SCOPE (Strategic Centrality-driven Overlay P2P Evolution)**. Rather than accepting overlay topology as an accidental byproduct, SCOPE formalizes topology formation as a decentralized, strategic network creation game. Individual peers act as autonomous rational agents executing an Observe–Orient–Decide–Act (OODA) control loop that maximizes a multi-objective utility function balancing degree centrality, link maintenance cost, triadic social clustering, and an empirical Proof-of-Throughput reputation metric.

Key contributions of this work include:
1. **Game-Theoretic Formulation and Finite Convergence Proof:** We prove that local rewiring dynamics terminate in finite time at a pure-strategy $\epsilon$-Nash equilibrium on the finite graph space $2^{\binom{N}{2}}$ under quasi-static evaluation and bounded memory. We mathematically establish that the maximum hub degree is strictly bounded ($k_{\max} \leq 55$), preventing degenerate collapse into a star topology while fostering a resilient, nested core–periphery architecture.
2. **Quantitative Core–Periphery and Synergistic Protocols:** We demonstrate that a nested core–periphery topology emerges in 100% of independent Monte Carlo trials (degree assortativity $r = -0.587$, Borgatti–Everett fit $\rho = 0.237$), reducing average path length by up to 51.1% ($N=500$) and cutting search hops by 77% under gradient-ascent routing. Furthermore, a continuous Logistic Differential Service model widens the economic incentive gap between honest peers and free-riding defectors by up to 18.5%.
3. **Rigorous Multi-Scale and Adversarial Validation:** We validate SCOPE through a unified 3-tier experimental framework: (i) controlled parameter ablation ($N=300$), (ii) full dynamic overlay simulation ($N=500$) with continuous churn and an adversarial stress suite of four distinct defector classes (naive liars, intermittent droppers, colluding Sybils, and sleeper agents) across malicious fractions up to 30%, and (iii) physical prototype benchmarks across 75, 100, and 150 containerized Docker peers communicating over real TCP sockets, demonstrating sub-millisecond file-transfer latency, low resource footprint (3.6–4.7% CPU, 36–45 MB RAM), and sub-second recovery ($<0.75$ s) after abrupt 10% node failures.

#### Alignment with the Aims & Scope of *Cluster Computing*
This manuscript directly addresses the core scope of *Cluster Computing: The Journal of Networks, Software Tools and Applications* at the intersection of high-performance distributed systems, decentralized overlay networking, and empirical systems software. SCOPE introduces an autonomous, multi-agent framework where decentralized nodes self-organize into high-efficiency distributed topologies, demonstrating verified fault tolerance, churn survivability, and communication overhead reduction. Furthermore, our live physical deployment of 75 to 150 Docker containers communicating via custom binary-prefixed TCP protocols validates the software tooling and protocol engineering required for large-scale distributed environments.

#### Mandatory Author Declarations
- **Originality:** This manuscript represents original work that has not been published previously, is not under consideration for publication elsewhere, and will not be submitted elsewhere while under review at *Cluster Computing*.
- **Author Approval:** All authors (Mayank Chauhan, Samarth Dave, Miwa Dharod, and Sheetal Chaudhari) have reviewed and approved the manuscript for submission.
- **Conflicts of Interest:** The authors declare no competing financial or non-financial interests.
- **Data and Code Availability:** The complete simulation codebase, Docker container configurations, and experimental datasets are publicly accessible at https://github.com/Mayank08082004/SCOPE.

#### Suggested Reviewers
1. **Prof. Dr. David L. Alderson**, Operations Research Department, Naval Postgraduate School, USA. (Expertise: Complex networks, robust topology design, network optimization).
2. **Prof. Dr. Matthew O. Jackson**, Department of Economics, Stanford University, USA. (Expertise: Strategic network formation games, game theory, social/economic networks).
3. **Prof. Dr. Peter Csermely**, Department of Medical Chemistry, Semmelweis University, Hungary. (Expertise: Core–periphery network architectures, centrality dynamics, topological resilience).
4. **Prof. Dr. Yatindra Nath Singh**, Department of Electrical Engineering, Indian Institute of Technology Kanpur, India. (Expertise: Peer-to-peer networks, incentive mechanisms, distributed protocol engineering).

Thank you very much for your time and consideration of our manuscript.

Sincerely,  
**Mayank Chauhan** (Corresponding Author)  
Department of Computer Engineering, Sardar Patel Institute of Technology, Mumbai, India  
Email: mayank.chauhan23@spit.ac.in  
