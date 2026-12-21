# SCOPE: Mentor Submission Dossier & Defense Q&A Guide

**Document Purpose:** This document provides everything you need to send to your faculty mentor (**Prof. Sheetal Chaudhari**, `sheetal_chaudhari@spit.ac.in`) alongside the manuscript. It includes the complete journal indexing dossier, publishing parameters, and an exhaustive Q&A preparation guide with simple, intuitive answers you can confidently explain verbally.

---

# PART 1: Journal Dossier & Publishing Parameters

### 1. Target Journal Overview
* **Journal Title:** *Cluster Computing: The Journal of Networks, Software Tools and Applications*
* **Publisher:** Springer Nature (New York / Cham / Dordrecht)
* **Journal Portal:** [https://link.springer.com/journal/10586](https://link.springer.com/journal/10586)
* **Journal ID:** `10586`
* **Print ISSN:** `1386-7857` | **Electronic ISSN:** `1573-7543`
* **Editor-in-Chief:** Prof. Yaser Jararweh (Jordan University of Science and Technology / Duquesne University)

### 2. Indexing & Quality Metrics (2025/2026 Clarivate & Scopus Data)
* **Web of Science / Clarivate JCR Quartile:** **Q1** in *Computer Science, Theory & Methods* and *Computer Science, Information Systems*
* **Scopus / SCImago Quartile:** **Q1** in *Computer Networks and Communications* and *Software*
* **Impact Factor (Clarivate JCR):** **~5.5** (5-Year Impact Factor: **~5.1**)
* **CiteScore (Scopus):** **8.4**
* **H-Index:** **75+**
* **Major Indexing Databases:**
  * Science Citation Index Expanded (SCI-E / Web of Science)
  * Scopus (Elsevier)
  * UGC-CARE List Group II (Recognized for all Indian university faculty promotions, Ph.D. requirements, and NAAC/NIRF ranking criteria)
  * DBLP Computer Science Bibliography
  * ACM Digital Library
  * INSPEC (IET) & EI Compendex

### 3. Publishing Model & Costs
* **Publishing Route:** **Hybrid / Transformative Journal**
* **Subscription Publishing Cost:** **₹0 / $0 (100% Free)**. There is **NO mandatory Article Processing Charge (APC)**. Authors publish for free under the standard subscription license (select *"Subscription / Traditional Publishing"* during final submission).
* **Optional Open Access:** Optional Gold Open Access is available if external grant funding requires it, but is completely voluntary.

### 4. Alignment with *Cluster Computing* Scope & Recent Citations
* **Scope Fit:** SCOPE addresses high-performance distributed systems, decentralized overlay networking, autonomous multi-agent systems, and empirical systems software.
* **Empirical Docker Prototype:** The live deployment of 75 to 150 Docker containers communicating via custom binary-prefixed TCP protocols validates distributed systems engineering.
* **Recent Journal Papers Cited (2022–2025):** The manuscript directly contextualizes and cites 7 recent publications from *Cluster Computing*:
  1. *Naveena & Lakshmi (2024)* — Adaptive resource search in mobile P2P environments (DOI: `10.1007/s10586-024-04332-7`)
  2. *Ma et al. (2024)* — P2P content delivery queueing models (DOI: `10.1007/s10586-023-04111-w`)
  3. *Shen et al. (2024)* — Differentiated service Geo/Geo/1+1 queueing in P2P networks (DOI: `10.1007/s10586-024-04428-0`)
  4. *Koochaksaraei (2024)* — Evolutionary game theory & double auctions in distributed exchange (DOI: `10.1007/s10586-023-04075-x`)
  5. *Ait Temghart et al. (2025)* — Best-response game-theoretic optimization in distributed edges (DOI: `10.1007/s10586-024-04886-6`)
  6. *Yousafzai et al. (2023)* — Decentralized incentive management & free-rider suppression (DOI: `10.1007/s10586-022-03557-8`)
  7. *Garc{\'i}a et al. (2024)* — ServiceNet distributed topology discovery architecture (DOI: `10.1007/s10586-024-04344-3`)

### 5. Authorship & Affiliation
1. **Mayank Chauhan** (First & Corresponding Author) — `mayank.chauhan23@spit.ac.in`
2. **Samarth Dave** (Co-Author) — `samarth.dave23@spit.ac.in`
3. **Miwa Dharod** (Co-Author) — `miwa.dharod23@spit.ac.in`
4. **Sheetal Chaudhari** (Faculty Mentor / Supervisor) — `sheetal_chaudhari@spit.ac.in`
* **Affiliation:** Department of Computer Engineering / Department of Computer Science and Engineering, Sardar Patel Institute of Technology (SPIT), Bhavan's Campus, Munshi Nagar, Andheri (West), Mumbai 400058, Maharashtra, India.

---

# PART 2: The 2-Minute Elevator Pitch (Explain Like I'm 5)

> **If Prof. Sheetal asks: *"Mayank, summarize what you have built and why it matters in simple terms."***

**Your spoken response:**
> *"Ma'am, in traditional decentralized systems like BitTorrent or Gnutella, when computers join the network, they connect to each other completely at random. Because the network forms randomly, finding files requires 'flooding'—shouting queries to everyone—which wastes massive bandwidth. Furthermore, selfish nodes ('free-riders') download files without sharing their own bandwidth.*
>
> *With **SCOPE**, we turned network formation into an autonomous strategy game. Instead of connecting at random, every peer runs a lightweight decision loop (the OODA loop). Each node looks around its immediate neighborhood and asks: 'Which connections give me the best shortcut to high-capacity hubs, keep me close to my friends, and minimize my maintenance costs?'*
>
> *Because every node behaves this way, the entire network self-organizes without any central server into an elegant **core--periphery structure** (like an airport hub-and-spoke system). Queries travel up the hubs in 77% fewer hops, the network heals itself under churn, and free-riders are automatically penalized by receiving 18.5% lower bandwidth.*
>
> *We proved mathematically that this game terminates at a stable Nash equilibrium without endless oscillations, and we validated it using both large-scale simulations ($N=500$) and a real testbed of 75+ containerized Docker peers communicating over actual TCP sockets."*

---

# PART 3: Comprehensive Mentor Q&A (Categorized Defense)

---

## Category A: Journal & Submission Strategy

### Q1. Why did you choose Springer's PPNA over an IEEE conference or another journal?
* **Why she is asking:** To ensure we didn't just pick a random journal, and to confirm that the paper won't get desk-rejected for being out-of-scope.
* **Easy Verbal Answer:**
  > *"Ma'am, PPNA (Peer-to-Peer Networking and Applications) is the premier, dedicated Springer journal specifically focused on decentralized architectures, overlay networks, and distributed systems. Rather than submitting to a general computer science journal where reviewers might not specialize in overlay topologies, PPNA has an active Special Issue on 'Adaptive and Resilient P2P Networks for Dynamic Environments'. Furthermore, our bibliography cites 6 recent (2021–2024) papers published in PPNA, proving that SCOPE directly advances conversations currently happening in this journal."*
* **Paper Backing:** Check Section 1 (Line 81–85) and Section 2 (Related Work).

### Q2. Is this journal Scopus/SCI indexed, and does it require any publication fees (APC)?
* **Why she is asking:** Faculty performance, NAAC accreditation, and SPIT institutional norms require Scopus/SCI-E indexing (UGC-CARE Group II) and typically prefer zero-cost publishing.
* **Easy Verbal Answer:**
  > *"Yes, Ma'am. PPNA is fully indexed in SCI-Expanded (Web of Science) and Scopus with an Impact Factor of 3.2 and CiteScore of 6.3, ranking firmly in Quartile 2 (Q2). Most importantly, it operates on a hybrid model where standard subscription publication is completely free (₹0 APC). We do not need any college funding or grant money to publish."*

### Q3. Why are there 28 references in the paper? Is that enough?
* **Why she is asking:** She might want to know if the literature review is comprehensive or if 28 references is too few.
* **Easy Verbal Answer:**
  > *"Yes, Ma'am. The 28 references represent a focused, high-density literature review with zero fluff. They cover three critical pillars:
  > 1. Foundational network science classics (Watts & Strogatz for small-world, Barabási for scale-free, Newman, and Borgatti for core-periphery structures).
  > 2. Game theory and strategic network formation foundations (Jackson & Wolinsky, Fabrikant, Monderer & Shapley potential games).
  > 3. State-of-the-art P2P overlay and incentive mechanisms, including 6 verified recent papers (2021–2024) published specifically in PPNA.
  > Every single citation has an active, verified DOI linking directly to the publisher's digital library."*
* **Paper Backing:** Check `sn-bibliography.bib` and Section 2.

---

## Category B: Motivation & Problem Formulation

### Q4. P2P is an old research area from the 2000s. Why is this research relevant in 2026?
* **Why she is asking:** To see if our research is outdated or relevant to modern distributed computing.
* **Easy Verbal Answer:**
  > *"Ma'am, while P2P started with file sharing, today modern decentralized systems—such as blockchain Layer-0 gossip networks (Ethereum/Bitcoin), InterPlanetary File System (IPFS), decentralized AI model training, and Edge-IoT swarms—all run on top of unstructured P2P overlays.
  > All of them face the exact same fundamental bottleneck: if the underlying overlay is formed at random, broadcast messages flood the network, latency spikes, and nodes leave randomly (churn). By solving autonomous topology optimization, SCOPE provides an efficient communication backbone for modern decentralized Web3, IoT, and edge networks."*
* **Paper Backing:** Section 1 (Background and Motivation).

### Q5. Why not just use structured P2P networks like Chord or Kademlia (DHTs)?
* **Why she is asking:** Reviewers often ask why you are improving unstructured P2P when DHTs already provide $O(\log N)$ lookup.
* **Easy Verbal Answer:**
  > *"Ma'am, Distributed Hash Tables (DHTs) like Chord enforce rigid mathematical geometries based on hash keys. While they work well in stable networks, under high churn (when nodes join and leave frequently), DHTs suffer from severe maintenance overhead because routing tables constantly break and require expensive multi-hop repair.
  > Unstructured overlays are lightweight and churn-resilient, but suffer from high search hops. SCOPE gives us the best of both worlds: it keeps the lightweight flexibility of unstructured networks while organically evolving a core--periphery backbone that cuts search hops by 77%."*
* **Paper Backing:** Section 1, paragraph 1.

---

## Category C: Mathematical Formulation & Game Theory

### Q6. Walk me through the utility function. What do the 4 terms represent?
* **Why she is asking:** This is the mathematical core of the paper. She will want to see if you understand your own formula.
* **Easy Verbal Answer:**
  > *"Ma'am, each peer $i$ evaluates a candidate neighbor $j$ using a 4-term utility function:
  > $$U_i(j) = \alpha [\ln(1 + k_j) + \omega_B B_j] - \beta \left(\frac{k_i}{k_0}\right) + \gamma S_{ij} + \delta T_{ij}$$
  > 1. **Centrality Term ($\alpha$):** Rewards connecting to high-degree ($k_j$) and high-betweenness ($B_j$) hubs with logarithmic diminishing returns. This pulls nodes toward central highways.
  > 2. **Maintenance Cost ($\beta$):** Penalizes peers for having too many connections ($k_i / k_0$). This stops nodes from greedily connecting to everyone.
  > 3. **Triadic Clustering Term ($\gamma$):** Uses Jaccard similarity ($S_{ij}$) to reward connecting to 'friends of friends'. This creates local triangles, giving the network fault tolerance if a hub fails.
  > 4. **Proof-of-Throughput Term ($\delta$):** Rewards connecting to neighbors who actually deliver packets ($T_{ij}$). Detected defectors get near-zero throughput ($\epsilon_T = 0.001$), causing honest nodes to disconnect from them."*
* **Paper Backing:** Section 3.3 (Equation 2).

### Q7. If everyone wants to connect to high-degree hubs, why doesn't the network collapse into a single giant star graph?
* **Why she is asking:** A classic flaw in degree-maximizing games is that one node becomes the only hub and crashes.
* **Easy Verbal Answer:**
  > *"Ma'am, we proved mathematically in Proposition A.3 that this cannot happen. Because our cost term is quadratic in total links ($\beta \frac{k_h}{k_0}$), the cost of maintaining a link grows linearly with degree. A hub will reject additional peripheral links once its degree exceeds a mathematical bound:
  > $$k_{\max} \leq k_0 \cdot \frac{\alpha}{\beta}\left(1 + \frac{\gamma + \delta}{\alpha}\right) \approx 55 \text{ links}$$
  > Once a hub reaches around 55 links, adding another link costs more than any utility that link could provide. This caps hub size and forces the network into a decentralized, multi-hub core--periphery structure rather than a fragile single star."*
* **Paper Backing:** Appendix A.3 (Proposition A.3, Lines 710–730).

### Q8. How do you prove that the network rewiring actually converges? Couldn't nodes swap links in an infinite loop?
* **Why she is asking:** In game theory, cyclic oscillations (chasing links forever) are a major risk.
* **Easy Verbal Answer:**
  > *"Ma'am, we prove convergence in Theorem 1 and Appendix A.2. 
  > 1. First, an $N$-node network has a finite graph state space ($2^{\binom{N}{2}}$ possible topologies).
  > 2. Second, our algorithm enforces a **10% hysteresis threshold ($\epsilon = 0.10$)**: an agent only swaps a link if the new link improves utility by at least 10% ($\Delta U \geq \epsilon U_{\min} > 0$).
  > 3. Because every accepted swap provides a strictly positive, bounded improvement on a finite state space, the system cannot cycle indefinitely and is guaranteed to terminate in finite time at a pure-strategy $\epsilon$-Nash equilibrium."*
* **Paper Backing:** Section 4.1 (Theorem 1) and Appendix A.2.

---

## Category D: Autonomous Agent Architecture & Routing

### Q9. What is the OODA loop and why did you use it instead of Reinforcement Learning or LLMs?
* **Why she is asking:** She wants to know why you chose an agent architecture and if it is computationally feasible.
* **Easy Verbal Answer:**
  > *"Ma'am, OODA stands for Observe--Orient--Decide--Act:
  > * **Observe:** The peer listens to 2-hop gossip heartbeats and updates its local memory ($M_{\max} = 100$).
  > * **Orient:** It calculates the 4-term utility for its current neighbors vs candidate peers.
  > * **Decide:** It selects the lowest-utility active link and checks if swapping it with the best candidate yields a >10% gain.
  > * **Act:** It atomically executes the TCP socket swap.
  >
  > We chose this deterministic agent loop over Deep Reinforcement Learning (RL) or LLMs because P2P routers process packets in milliseconds. Deep RL or LLMs introduce seconds of GPU latency and unpredictable non-deterministic actions. Our OODA loop evaluates in microseconds on standard CPUs with zero GPU overhead."*
* **Paper Backing:** Section 3.4 (Lines 230–270) and Fig. 2.

### Q10. How does Gradient-Ascent Routing work?
* **Why she is asking:** Topology is useless unless routing takes advantage of it.
* **Easy Verbal Answer:**
  > *"Ma'am, when a peer wants to find a file, it forwards the query to whichever immediate neighbor has the highest degree centrality. Because the network has evolved a core--periphery hierarchy, following this steepest centrality gradient directs the query into the densely connected core within 1–2 hops.
  > Hubs maintain local cached directories of their peripheral neighbors' files, so the query is resolved almost immediately without flooding the entire network. This is why our search hop count drops by 77% compared to random forwarding."*
* **Paper Backing:** Section 3.5 (Gradient-Ascent Routing Engine).

---

## Category E: Experimental Validation & Baselines

### Q11. Explain your 3-Tier Multi-Scale experimental setup. Why three tiers?
* **Why she is asking:** To check the credibility and thoroughness of your empirical results.
* **Easy Verbal Answer:**
  > *"Ma'am, we designed a rigorous 3-Tier experimental methodology to validate SCOPE from theory to practice:
  > * **Tier 1: Controlled Parameter Sweeps ($N=300$):** We isolate each hyperparameter ($\alpha, \beta, \gamma, \delta$) in churn-free Monte Carlo simulations to prove that the equations behave as predicted.
  > * **Tier 2: Full-Scale Dynamic Network Simulation ($N=500$):** We introduce continuous churn (5% of nodes joining/leaving per cycle), routing traffic, and adversarial defectors (up to 40% free-riders).
  > * **Tier 3: Physical Containerized Prototype (75+ Docker Peers):** We deployed 75 real Linux containers communicating over real TCP sockets to prove that SCOPE works over real operating system network stacks with packet serialization, latency, and socket lifecycle management."*
* **Paper Backing:** Section 5.1 (Multi-Scale Experimental Methodology).

### Q12. What are the headline numbers? What results should we highlight to reviewers?
* **Why she is asking:** She wants the exact elevator numbers for the paper's contribution.
* **Easy Verbal Answer:**
  > *"Ma'am, compared to baseline unstructured overlays, SCOPE achieves:
  > 1. **32.1% reduction in Average Path Length (APL)** (from 3.65 down to 2.48 hops).
  > 2. **32-fold increase in Clustering Coefficient** (from 0.0104 up to 0.3329), providing dense triadic backup paths.
  > 3. **77% reduction in query search hops** under Gradient-Ascent routing.
  > 4. **18.5% wider incentive bandwidth separation** protecting honest nodes from free-riders.
  > 5. **96.8% network giant component preservation** even under intense churn."*
* **Paper Backing:** Section 5.2 (Table 1 and Table 3).

---

## Category F: Security & Defector Deterrence

### Q13. How does SCOPE prevent Free-Riders and Adversarial Defectors?
* **Why she is asking:** P2P networks are notorious for free-riding (BitTorrent leechers). She will want to know how SCOPE enforces fairness.
* **Easy Verbal Answer:**
  > *"Ma'am, we address free-riders on two levels:
  > 1. **Topological Exclusion (Proposition 2):** When a peer defects (drops queries or refuses to upload), its observed throughput drops to $\epsilon_T = 0.001$. In our utility formula, the throughput term ($\delta T_{ij}$) collapses. Honest nodes realize this node hurts their utility and swap it out for an honest node. Defectors are pushed to the outer periphery.
  > 2. **Bandwidth Penalty (Logistic Differential Service):** Hubs allocate upload bandwidth based on a logistic contribution function. Honest contributors get full bandwidth ($\mu_{\mathrm{BW}} = 1.0$), while defectors get restricted to baseline trickle bandwidth ($\mu_{\mathrm{BW}} = 0.2$). Even under 40% adversarial defectors, honest peers maintain a 71% higher payoff than defectors."*
* **Paper Backing:** Section 3.6, Section 4.3 (Proposition 2), and Section 5.4 (Table 4).

---

# PART 4: Summary of Files to Send to Prof. Sheetal Chaudhari

When emailing Prof. Sheetal Chaudhari, you should attach:
1. **The Compiled PDF of the Manuscript** (compiled from Overleaf).
2. **`MENTOR_SUBMISSION_AND_DEFENSE_GUIDE.md`** (this document, summarizing the journal indexing, Q2 status, and Q&A).
3. **`COVER_LETTER.md`** (the formal cover letter for the Special Issue).
4. **The Project Repository Link:** [https://github.com/Mayank08082004/SCOPE](https://github.com/Mayank08082004/SCOPE)

---

### Suggested Email Draft to Prof. Sheetal Chaudhari

**Subject:** Manuscript Submission Draft & Target Journal Dossier — SCOPE (PPNA Special Issue)

Dear Prof. Sheetal,

I hope this email finds you well.

We have finalized the manuscript for our research project, titled **"SCOPE: A Strategic Centrality-Driven Framework for Adaptive Peer-to-Peer Network Evolution"**, formatted according to the official Springer Nature template.

We are targeting the Springer journal **Peer-to-Peer Networking and Applications (PPNA)** (ISSN: 1936-6442, Journal ID: 12083) for their active Special Issue on **"Adaptive and Resilient P2P Networks for Dynamic Environments"** (Submission Deadline: December 30, 2026).

Here is a brief summary of the journal metrics:
* **Indexing:** SCI-Expanded (Web of Science), Scopus, UGC-CARE Group II
* **Quartile Rank:** **Q2** (Scopus Computer Networks & Software; Clarivate JCR)
* **Impact Factor:** **3.2** (5-Year IF: 3.3) | **CiteScore:** **6.3**
* **Publication Fee (APC):** **₹0 (100% Free under standard subscription publishing)**

In the author metadata and declarations, your role has been designated as **Faculty Mentor and Supervisor** (*Supervision and Mentorship* under CRediT taxonomy), with your official email (`sheetal_chaudhari@spit.ac.in`).

Attached please find:
1. The complete manuscript PDF.
2. A comprehensive Submission & Defense Guide summarizing the journal metrics, core architectural mechanics, and answers to anticipated technical questions.
3. The formal Cover Letter tailored for the Special Issue editors.

The complete simulation and containerized prototype source code is publicly accessible on our project repository: https://github.com/Mayank08082004/SCOPE.

I would be grateful for your review and guidance before we finalize the submission on Springer Editorial Manager. I look forward to discussing any questions you may have.

Sincerely,  
**Mayank Chauhan**  
B.Tech, Department of Computer Engineering  
Sardar Patel Institute of Technology (SPIT), Mumbai  
Email: mayank.chauhan23@spit.ac.in  
