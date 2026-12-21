# SCOPE: Live Demonstration Master Script & Playbook
### *Complete Step-by-Step Operator Guide & Spoken Script for Viva / Project Defense*

**Project:** SCOPE: Strategic Centrality-driven Overlay P2P Evolution  
**Target Publication:** Springer *Cluster Computing* (SCIE, Q1, IF ~5.5)  
**Authors:** Mayank Chauhan, Samarth Dave, Miwa Dharod  
**Demo Duration:** ~5 to 7 Minutes  
**Web App URL:** `http://localhost:5173`  

---

## 📋 Pre-Demo Setup Checklist (Do This 10 Mins Before Examiners Arrive)

Before the panel sits down, open **3 terminal tabs** and your browser to ensure all services are warm:

```
┌─────────────────────────┬─────────────────────────┬─────────────────────────┐
│       TERMINAL 1        │       TERMINAL 2        │       TERMINAL 3        │
│   Simulation Backend    │   Docker Swarm & C2     │    React Frontend UI    │
│                         │                         │                         │
│  cd ~/Documents/SCOPE   │  cd ~/Documents/SCOPE   │  cd ~/Documents/SCOPE/  │
│  python app.py          │  docker compose up -d   │     frontend            │
│  (Runs on Port 5001)    │  (Tracker on Port 5002) │  npm run dev            │
│                         │                         │  (Runs on Port 5173)    │
└─────────────────────────┴─────────────────────────┴─────────────────────────┘
```

### Verification Checks:
1. Open browser tab: `http://localhost:5173` (Should load the SCOPE dashboard).
2. Check top navigation: Click **"Simulation"** $\to$ should say `Online` (green badge).
3. Click **"TCP Network"** $\to$ should show live active nodes and edges.
4. Have your **PDF Presentation** open in another window (`Cmd + Tab` ready).

---

# 🎬 The Live Demo Playbook (Act-by-Act)

```
  ┌──────────────────────────────────────────────────────────────┐
  │  ACT 1: The Opening Pitch & Simulation Engine (/simulation)  │
  │  • Explain OODA & Utility (Sliders: α, β, γ, δ)              │
  │  • Click "Run steps": Show APL decay & Core Hub emergence    │
  │  • Click "Download Results" (CSV Telemetry)                  │
  └──────────────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
  ┌──────────────────────────────────────────────────────────────┐
  │  ACT 2: The Physical Docker Swarm C2 Dashboard (/network)    │
  │  • The Big Reveal: 75 isolated Linux containers on real TCP  │
  │  • Honest Nodes (Blue) vs Defectors (Orange)                 │
  └──────────────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
  ┌──────────────────────────────────────────────────────────────┐
  │  ACT 3: Live P2P File Transfer (Gradient Ascent in Action)   │
  │  • Select Source & Target node $\to$ Click "Execute Transfer" │
  │  • Watch Route Trace climb the hub highway in 2–3 hops       │
  └──────────────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
  ┌──────────────────────────────────────────────────────────────┐
  │  ACT 4: The Adversarial Black Hole Attack                    │
  │  • Transfer through a Defector $\to$ Shows DROPPED_BY_DEFECTOR│
  │  • Open C2 Inspector $\to$ Click "Cure Node" (Make Honest)   │
  └──────────────────────────────┬───────────────────────────────┘
                                 │
                                 ▼
  ┌──────────────────────────────────────────────────────────────┐
  │  ACT 5: The Showstopper: Live Churn & Sub-Second Healing!    │
  │  • Select a top Super Hub $\to$ Click "Terminate Instance"   │
  │  • Watch live sockets re-stabilize in < 0.75 seconds!        │
  └──────────────────────────────────────────────────────────────┘
```

---

## ACT 1: Simulation Engine & Mathematical Self-Organization

* **URL on Screen:** `http://localhost:5173/simulation`
* **What to Show:** The Apple-style minimalist simulation dashboard, parameter sliders ($\alpha, \beta, \gamma, \delta$), Adjacency Matrix heatmap, and line charts.

### 🗣️ What to Say (Hinglish / English):
> "Good morning respected professors. To begin our live demonstration, we first show our **Phase 4 Multi-Scale Simulation Engine**, which connects directly to our Python mathematical backend.
>
> **[Point to Control Panel Sliders]**  
> Here, you can see the real-time controls for our multi-objective utility function:
> * **$\alpha$** is Centrality Attraction (diminishing logarithmic degree).
> * **$\beta$** is Maintenance Cost (the degree ceiling governor).
> * **$\gamma$** is Jaccard Social Similarity (triadic closure).
> * **$\delta$** is our Proof-of-Throughput weight, which links physical forwarding performance directly into topology formation.
>
> **[Action: Click 'Initialize graph' then click 'Run steps']**  
> As I run the simulation ticks, watch the graphs update live:
> 1. **Average Path Length (APL):** Drops sharply from $\approx 5.4$ hops down toward $2.31$ hops—compressing topological distance by over $50\%$.
> 2. **Clustering Coefficient:** Spikes by more than $40\times$ (reaching $\approx 0.25$), proving that dense triangular backup paths are forming.
> 3. **Adjacency Matrix Heatmap:** Notice the dense top-left block emerging autonomously—this is the visual signature of our **Super-Peer Core**.
>
> **[Action: Click 'Download Results']**  
> With one click, our operator can export the live telemetry directly to CSV for archival and journal plotting."

---

## ACT 2: The Physical Docker Swarm (The Big Reveal)

* **Action:** Click **"TCP Network"** in the top navigation bar to switch to `http://localhost:5173/network`.
* **What to Show:** The dark canvas rendering live nodes and edges with D3-force physics, top telemetry tiles (Dropped vs Transmitted), and the Super Hubs sidebar.

### 🗣️ What to Say (Hinglish / English):
> "Mathematical array simulations are clean, but our goal was to prove that SCOPE survives the chaos of real networking.
>
> **[Point to the Network Canvas]**  
> What you are looking at right now is **NOT a simulation**. This is a **live physical deployment of 75 isolated Docker containers**, orchestrated via Docker Compose and communicating over raw operating system TCP socket streams.
>
> * **Blue Nodes:** Are **Honest Peers** executing our asynchronous OODA loop in background Python threads.
> * **Orange Nodes:** Are **Malicious Defectors** injecting degree lies and black-hole drops.
> * **The Force Layout:** Notice how the nodes are naturally organizing themselves into a center cluster—the core hubs—with edge nodes radiating outward as leaves.
> * **Top Telemetry:** You can see live packet counters: transmitted queries vs dropped defector packets tracked in real time."

---

## ACT 3: Live P2P File Transfer (Gradient Ascent in Action)

* **Action:** 
  1. Scroll down to the **"P2P File Transfer Simulator"** card.
  2. In **Source Node**, pick a low-degree peripheral leaf node (e.g., `node-12` or `node-35`).
  3. In **Target Node**, pick another peripheral node (e.g., `node-48`).
  4. Click **"Execute Transfer"**.
* **What to Show:** The status changes to `SUCCESS`, and the **Route Trace** pill sequence appears below.

### 🗣️ What to Say (Hinglish / English):
> "Now let us execute an end-to-end P2P file search.
>
> **[Action: Click 'Execute Transfer']**  
> Watch the Route Trace:  
> `node-12` $\to$ `hub-node-4` $\to$ `hub-node-1` $\to$ `target-node-48`.
>
> In a traditional Gnutella network, this query would have spawned thousands of duplicate flooding packets across the network.  
> But with SCOPE's **Memory-Assisted Gradient Ascent**:
> 1. The query immediately climbed upward to the steepest-degree super-hub in **1 hop**.
> 2. The hub checked its local cluster index table and resolved the file location.
> 3. It routed directly to the target in **just 3 hops total**!
>
> Zero query flooding, zero global routing tables, and zero bandwidth waste."

---

## ACT 4: The Adversarial Black Hole Attack

* **Action:**
  1. In the file transfer box, select a transfer where a route passes through an Orange Defector, or pick a Defector as the destination.
  2. Click **"Execute Transfer"**.
  3. The status box turns orange with an alert: `Status: DROPPED BY DEFECTOR`.
  4. Click on that orange node on the canvas. The right-hand **Node Inspector** drawer opens.
* **What to Show:** The Node Inspector shows the node's container IP, degree, and status `DEFECTOR`. Point to the **"Cure Node (Make Honest)"** button.

### 🗣️ What to Say (Hinglish / English):
> "Now let us see what happens when the network is under attack.
>
> **[Point to the Orange Dropped Status]**  
> Here, a defector node advertised a fake high degree to appear like a vital hub. The greedy routing algorithm forwarded the query to it, but the defector silently dropped the packet into a **Black Hole**!
>
> **[Point to Node Inspector on the Right]**  
> In our C2 terminal, we can inspect this container's live telemetry: its TCP degree and internal IP.
>
> In pure graph theory, this attack would be fatal. But in SCOPE, as soon as this defector drops packets, its **Proof-of-Throughput score plummets to $T = 0.001$**. Honest neighbors immediately lose their $+0.30$ throughput utility bonus, and within a few OODA cycles, honest peers sever connections to this black hole.
>
> **[Action: Click 'Cure Node (Make Honest)']**  
> We can inject dynamic state changes from our C2 dashboard, turning defectors honest or infecting honest peers on the fly."

---

## ACT 5: The Showstopper — Live Churn & Sub-Second Healing!

* **Action:**
  1. Look at the **"Super Hubs"** ranking list on the left side.
  2. Click on the **#1 Top Super Hub** (the node with the highest degree, e.g., degree 18 or 24).
  3. The Node Inspector opens for this critical hub.
  4. Point to the red **"Terminate Instance"** button (`KILL`).
  5. Click **"Terminate Instance"**.
* **What to Show:** 
  * The node terminates.
  * In the network canvas, watch the surrounding edges instantly snap and reconnect to neighboring nodes in the force graph.
  * Point to the active node count and edge count adjusting smoothly.

### 🗣️ What to Say (Hinglish / English):
> "For our final demonstration, let us test the most extreme failure mode in distributed computing: **Catastrophic Hub Churn**.
>
> What happens if the most vital, highly-connected super-hub in the network suddenly crashes?
>
> **[Action: Click 'Terminate Instance']**  
> I have just sent a `KILL` signal terminating the primary core hub container.
>
> **[Pause for 1 second, point to canvas re-stabilizing]**  
> Watch the live topology:
> 1. The TCP socket threads immediately detected the connection reset.
> 2. The affected peers fell back to their 2-hop candidate memory.
> 3. Because our social similarity term ($\gamma S_{ij}$) had already woven triangular backup connections, alternative paths were already in place.
> 4. The overlay **fully re-stabilized in under one second** ($0.38\text{s}$ to $0.75\text{s}$), without crashing the network or triggering a cascade failure!
>
> This live test validates our Phase 4 container benchmarks published in our Springer manuscript."

---

## 🏁 The Closing Statement (Handoff to Q&A)

### 🗣️ What to Say:
> "To summarize our demonstration:
> 1. We showed how **autonomous OODA agents** self-organize random graphs into structured **core–periphery highways**, cutting path lengths by over $50\%$.
> 2. We proved that **Gradient Ascent Routing** resolves content in an average of **$2.4$ hops** with zero flooding.
> 3. We demonstrated **adversarial resilience** against black-hole defectors using Proof-of-Throughput.
> 4. And we proved **sub-second self-healing** across live Docker containers under severe node failure.
>
> SCOPE bridges game-theoretic network formation with real-world operating system socket engineering.
>
> Thank you, and we are now ready to take your questions."

---

# 🚨 Emergency Troubleshooting Playbook (Failsafes)

If anything unexpected happens during your live presentation, **stay calm** and use these quick fixes:

| Problem on Screen | Quick Diagnosis | Exact Terminal Fix |
| :--- | :--- | :--- |
| **"Tracker Offline" error on UI** | Tracker container or process on port 5002 is not running. | Run in terminal: `python src/network/tracker.py` or `docker compose up -d tracker`. |
| **Simulation Dashboard shows "Offline"** | `app.py` simulation backend on port 5001 is stopped. | Run in terminal: `python app.py`. |
| **Docker containers won't start (Port conflict)** | Port 5002 is occupied by an old orphaned process. | Kill old process: `lsof -ti:5002 \| xargs kill -9` then restart `docker compose up -d`. |
| **Canvas graph freezes or lags on projector** | Browser hardware acceleration or D3 physics thread is overloaded. | Refresh the browser tab (`Cmd + R`). The tracker state persists in memory. |
| **Examiner says: "Scale to 150 nodes right now!"** | They want to see the Phase 4 benchmark scale live! | Run in terminal:  <br/>`docker compose up -d --scale node=135 --scale defector=15 --no-recreate` <br/>The canvas will expand live to 150 nodes! |

---

### Pro-Tips for Presentation Day:
* **Mouse Pointer:** Use a large mouse cursor (System Settings $\to$ Accessibility $\to$ Display $\to$ Pointer Size) so professors sitting 10 feet away can easily follow where you click.
* **Keep Docker Running:** Start Docker 5 minutes before your slot so all 75 containers have finished their initial TCP handshake exchanges before you present.
* **Smile & Be Proud:** You have built a complete, production-grade distributed system with real Docker containers, TCP sockets, and game theory. You are in total command of this demo!
