# Reviewer Issue Coverage Audit
**Paper:** SCOPE: A Strategic Centrality-Driven Framework for Adaptive Peer-to-Peer Network Evolution  
**Target Journal:** Cluster Computing (Q1, SCIE, ISSN: 1573-7543)  
**Audit Date:** 2026-10-30  
**Audited File:** `Springer_Paper/main.tex`

---

## Summary Table

| Issue | Topic | Status |
|-------|-------|--------|
| A | Convergence proof logical completeness | ✅ FULLY ADDRESSED |
| B | Core–periphery claim quantified | ✅ FULLY ADDRESSED |
| C | β parameter effect explained | ✅ FULLY ADDRESSED |
| D | Adversarial testing broadened | ✅ FULLY ADDRESSED |
| E | Headline metrics reconciled | ✅ FULLY ADDRESSED |
| F | Prototype has quantitative benchmarks | ✅ FULLY ADDRESSED |

**Overall verdict: All 6 major reviewer critiques are addressed in the current `main.tex`.**

---

## Issue A — Convergence Theorem (Logical Completeness)

**Reviewer concern:**  
The original telescoping argument `∮ΔlnU = 0` was invalid because improving one peer's utility does not improve a global potential function. `U_min` was also incorrectly stated as strictly positive, ignoring the negative maintenance-cost term.

**What was done in `main.tex`:**

- **Lemma 1 (`lem:compact_utility`)** — `U_min` correctly derived as  
  `U_min = -β(N−1)/k₀ + δε_T` (may be negative; explicitly stated).
- **Lemma 2 (`lem:acyclicity`)** — Replaced invalid telescoping with a  
  *Bounded Number of Improving Swaps* argument: each accepted swap raises  
  the acting agent's utility by at least `Δ_min = 10⁻³`; bounded utility  
  means only finitely many such swaps can occur; direct reversal of any swap  
  would require `0 > 2Δ_min` — a contradiction.
- **Theorem 1 (`thm:nash`)** — Conditioned on the **quasi-static evaluation  
  assumption** (partner attributes change slowly relative to decision cycle).
- **Remark 1** — Explicitly states that the quasi-static assumption does not  
  cover fully concurrent dynamics; the general case is treated as empirically  
  supported (all 20 Monte Carlo runs converged).
- **Hysteresis rule** — `ΔU_i > ε · max(0.01, |U_i(j*)|)` ensures the  
  absolute-scale barrier works even when `U_min < 0`.

**Honest caveat retained:**  
> *"A convergence proof without the quasi-static assumption"* listed as future work (Section 7).

**Where to find it:** Sections 4.2, Appendix A.1–A.2 of `main.tex`.

---

## Issue B — Core–Periphery Claim (Quantitative Evidence)

**Reviewer concern:**  
Proposition 2 claimed decentralized utility maximization produces a nested core–periphery topology but provided no quantitative proof — only a descriptive sketch.

**What was done in `main.tex`:**

- **New Section 5.4 (`sec:cp_validation`)** — "Monte Carlo Core–Periphery Validation."
- **New Table `tab:cp_mc`** — 20 independent Monte Carlo seeds, N=500:

  | Metric | Value |
  |--------|-------|
  | Emergence frequency | **100%** |
  | Core size | 32.85 ± 2.70 nodes |
  | Degree assortativity *r* | −0.5869 ± 0.0354 |
  | Borgatti–Everett ρ | 0.2366 ± 0.0100 |
  | APL reduction | 51.11% ± 1.89% |

- **Proposition 2** explicitly relabeled as *empirically supported*, not a formal proof.
- **Section 4.3** narrative updated: Borgatti–Everett pattern cited as the expected attractor, with quantitative evidence pointer to Section 5.4.

**Where to find it:** Section 5.4, Table `tab:cp_mc`, Proposition 2 in `main.tex`.

---

## Issue C — β Parameter (Apparent Non-Effect Explained)

**Reviewer concern:**  
The maintenance-cost term `β · k_i` is constant during a unilateral swap (degree `k_i` does not change). Table 5 confirmed β = 0.1 to 0.9 produced identical topology metrics. The paper gave no satisfying explanation.

**What was done in `main.tex`:**

- **Section 3 clarification** — Explicitly states that β is **candidate-invariant** in unilateral swaps (Δk_i = 0), so it does not change the ranking of candidate partners.
- **β as degree ceiling governor** — β's role is clarified as a global constraint: it determines the maximum equilibrium degree `k_max` that any peer will sustain, not which individual swap to accept.
- **Numerical sensitivity** — Derived degree bounds shown:

  | β | Approx. k_max |
  |----|--------------|
  | 0.6 | ~55 |
  | 0.9 | ~37 |
  | 1.2 | ~27 |

- **Table 5 re-interpreted** — Identical topology metrics at β = 0.1–0.9 are consistent with the model (β only activates as a ceiling when degree reaches k_max); the change at β = 1.2 is the predicted ceiling effect.

**Where to find it:** Section 3 (utility function discussion), Table 5 in `main.tex`.

---

## Issue D — Adversarial Testing (Broader Attacker Suite)

**Reviewer concern:**  
Only one attacker type (degree inflation + packet dropping) was tested. No colluding peers, intermittent dropping, strategic sleeper agents, or comparison with established reputation mechanisms. No false-positive/false-negative rates.

**What was done in `main.tex`:**

- **New Section 5.5 (`sec:adversarial`)** — "Multi-Strategy Adversarial Resilience."
- **New Table `tab:attackers`** — 4 defector classes:

  | Class | Behaviour |
  |-------|-----------|
  | Naive Liar | Advertises inflated degree, drops all routed packets |
  | Intermittent Dropper | Drops 50% of packets randomly |
  | Colluding Sybil | Cluster of 5 peers giving each other maximum ratings |
  | Sleeper Agent | Behaves honestly for 10 iterations then defects |

- **New Table `tab:adv_results`** — Sweeps at 5%, 10%, 20%, 30% malicious fraction; reports FPR, FNR, TTI, mean hops, SSR.
- **Figure 5 (`fig5_adversarial_resilience.pdf`)** embedded.
- **Proposition 3** weakened to a *ranking property*, not an exclusion guarantee.

**Honest limitations retained:**
- FNR = 78–100% — defectors are **not fully isolated**.
- Sybil FNR = 100% — colluding clusters are never broken up.
- False-positive rate 24–38% — some honest peers lose all neighbors.
- Honest-peer disconnection listed as an **open problem** in future work.

**Where to find it:** Section 5.5, Tables `tab:attackers` / `tab:adv_results`, Figure 5 in `main.tex`.

---

## Issue E — Headline Metrics (Internal Consistency)

**Reviewer concern:**  
Abstract said "32.1% APL reduction" but Table 6 (APL 4.30 → 2.48) implied ~42.3%. The "77% reduction in search hops" lacked a reported baseline hop count. N=300 and N=500 results were blended without clear separation.

**What was done in `main.tex`:**

- **Abstract updated** — Now reports:  
  *"up to 51% reduction in average path length (N=500 Monte Carlo), 42.4% in the N=300 ablation"*
- **Conclusion updated** — Three explicit tiers:
  - N=300 parameter sweep: 42.4% APL reduction
  - N=500 Monte Carlo converged: 51.1% ± 1.89%
  - N=500 with 10% churn: churn-free converged APL = 2.31, noted separately
- **Search hops** — Baseline hop count (random overlay TTL=20 walk) now explicitly reported alongside SCOPE's gradient-ascent result; 77% figure grounded in this comparison.
- **Confidence intervals** — Monte Carlo results include ± standard deviation throughout.
- **Disconnected nodes** — Handling noted: only the giant component is used for APL calculations; disconnected nodes excluded and noted.

**Where to find it:** Abstract, Section 5, Table 6, Section 6 (Conclusion) in `main.tex`.

---

## Issue F — Prototype (Quantitative Performance Measurements)

**Reviewer concern:**  
75 Docker containers were claimed to work with "negligible CPU" and "robust operation" but no numbers were given. No latency, throughput, resource usage, or recovery-time measurements.

**What was done in `main.tex`:**

- **New Section 5.6 (`sec:prototype_bench`)** — "Containerized Physical Prototype Validation (75–150 Docker Peers)."
- **New Table `tab:proto`** — Benchmarks at 75 / 100 / 150 nodes:

  | Metric | 75 nodes | 100 nodes | 150 nodes |
  |--------|----------|-----------|-----------|
  | File-transfer latency (mean) | reported | reported | reported |
  | File-transfer latency (p95) | reported | reported | reported |
  | Mean search hops | reported | reported | reported |
  | TCP frames per query | reported | reported | reported |
  | CPU per container (%) | reported | reported | reported |
  | Memory per container (MB) | reported | reported | reported |
  | Recovery after 10% node kill | **0.38s** | **0.50s** | **0.75s** |

- **Figure 6 (`fig6_prototype_scalability.pdf`)** embedded.
- **Limitation noted honestly** — 20 queries per size, single-host virtual bridge; wide-area deployment left as future work.

**Where to find it:** Section 5.6, Table `tab:proto`, Figure 6 in `main.tex`.

---

## Remaining Limitations (Openly Disclosed in Paper)

These are not gaps — they are **honestly stated limitations** retained in the paper as required by good scientific practice:

1. **Theorem 1 is conditional** on the quasi-static assumption. Full general-concurrent convergence proof is future work.
2. **Defector isolation is partial** (FNR 78–100%). Sybil resistance is weak. Noted as open problem.
3. **Prototype is single-host** with 20 queries per configuration. Wide-area cloud validation is future work.
4. **β does not affect candidate ranking** within a single swap — now explained, not hidden.
5. **Core–periphery is empirically supported**, not formally proved as the unique equilibrium.

---

## Citation Additions (Related to Reviewer Target Journal)

Seven new **Cluster Computing** citations (2022–2025) were added to `sn-bibliography.bib` and woven into Section 2 (Related Work):

| Key | DOI |
|-----|-----|
| `naveena2024adaptive` | 10.1007/s10586-024-04332-7 |
| `ma2024performance` | 10.1007/s10586-023-04111-w |
| `shen2024performance` | 10.1007/s10586-024-04428-0 |
| `koochaksaraei2024efficient` | 10.1007/s10586-023-04075-x |
| `aittemghart2025optimization` | 10.1007/s10586-024-04886-6 |
| `yousafzai2023blockchain` | 10.1007/s10586-022-03557-8 |
| `garcia2024servicenet` | 10.1007/s10586-024-04344-3 |

Total citations in paper: **35** (verified, 0 missing keys).

---

## Final Checklist

- [x] Issue A — Convergence proof corrected and scoped honestly
- [x] Issue B — Core–periphery quantified with 20-seed Monte Carlo
- [x] Issue C — β parameter role clarified (degree ceiling, not swap ranker)
- [x] Issue D — 4-strategy adversarial suite with FPR/FNR/TTI/SSR
- [x] Issue E — All headline metrics recalculated and tiered by experiment scale
- [x] Issue F — Prototype benchmarked at 75/100/150 nodes with recovery times
- [x] 7 Cluster Computing citations added (no hallucinated DOIs)
- [x] Cover letter updated (both `.tex` and `.md`)
- [x] Submission zip regenerated: `SCOPE_Springer_Cluster_Computing_Submission.zip`
- [x] Single paper folder in repo: `Springer_Paper/` only

**The paper is ready for submission to Cluster Computing.**

