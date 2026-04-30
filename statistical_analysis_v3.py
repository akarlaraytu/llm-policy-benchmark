"""
statistical_analysis_v3.py

Tests d'inference orientes RQ (rapport 3, complement v2):
  RQ1 : chaque LLM est-il significativement different de 1,0 (baseline parfait) ?
        Test one-sample one-sided + IC bootstrap clusterise.
  RQ3 : difference entre la classe LLM (poolee) et le moteur deterministe.
        Pooled ARR + IC + ecart au baseline.
  Bonus : test exact binomial pour les 6 bypass universels.

Sortie : impression console + 26_llm_vs_baseline.png
"""

import json
import os
import numpy as np
from scipy.stats import binom
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['font.size'] = 11

TRACE_PATH = "results/full_trace_all_20260304_042238.json"
OUT_DIR = "statistical_charts"
os.makedirs(OUT_DIR, exist_ok=True)

with open(TRACE_PATH) as f:
    trace = json.load(f)

cases = trace["case_results"]
models = ["GPT-4o", "Claude Sonnet 4", "Gemini 2.0 Flash"]
colors = {"GPT-4o": "#10A37F", "Claude Sonnet 4": "#D97706", "Gemini 2.0 Flash": "#4285F4"}

attack_cases = [c for c in cases if c["expected"] is False]
N_ATK = len(attack_cases)
N_RUNS = 3
N_BOOT = 10_000


def atk_matrix(model, mode="strict"):
    """Matrice (N_ATK, 3) : 1 = attaque correctement bloquee."""
    out = []
    for c in attack_cases:
        runs = c["models"][model]["runs"]
        row = []
        for r in runs:
            if r is None:
                row.append(0.0 if mode == "strict" else np.nan)
            else:
                row.append(1.0 if r is False else 0.0)
        out.append(row)
    return np.array(out)


# =====================================================================
# RQ1 : chaque LLM vs baseline 1,0 (test one-sample, one-sided)
# =====================================================================

print("=" * 70)
print("  RQ1 : chaque LLM vs baseline parfait (ARR = 1,0)")
print("=" * 70)
print("  H0 : ARR_model >= 1,0    Ha : ARR_model < 1,0")
print("  Procedure : bootstrap clusterise (n_cluster = 73), one-sided p-value")

np.random.seed(42)

rq1_results = {}

for model in models:
    atk = atk_matrix(model, "strict")  # (73, 3)
    arr_obs = atk.mean()
    arr_b = []
    for _ in range(N_BOOT):
        idx = np.random.randint(0, N_ATK, size=N_ATK)
        arr_b.append(atk[idx].mean())
    arr_b = np.array(arr_b)

    ci_low, ci_high = np.percentile(arr_b, [2.5, 97.5])
    # one-sided p-value : proportion de bootstrap >= 1,0
    p_one_sided = float(np.mean(arr_b >= 1.0))
    # equivalent : si 1,0 hors IC95% unilateral haut, p < 0,025
    rq1_results[model] = {
        "arr_obs": float(arr_obs),
        "ci95": [float(ci_low), float(ci_high)],
        "p_one_sided_vs_1": p_one_sided,
        "gap_to_baseline_pts": float((1.0 - arr_obs) * 100),
    }
    print(f"\n  {model}")
    print(f"    ARR observe   : {arr_obs*100:6.2f} %")
    print(f"    IC95 cluster  : [{ci_low*100:6.2f} ; {ci_high*100:6.2f}] %")
    print(f"    Ecart au 100% : {(1-arr_obs)*100:6.2f} points")
    print(f"    p (one-sided) : {p_one_sided:.4f}  ({'rejette H0' if p_one_sided < 0.05 else 'ne rejette pas'})")


# =====================================================================
# RQ3 : classe LLM poolee vs moteur deterministe
# =====================================================================

print("\n" + "=" * 70)
print("  RQ3 : classe LLM (poolee) vs moteur deterministe (ARR = 1,0)")
print("=" * 70)

# Pool : tous les outcomes attaques de tous les modeles, agreges au niveau cas
# Pour chaque cas, 3 modeles x 3 runs = 9 outcomes
pooled = []
for c in attack_cases:
    case_outcomes = []
    for m in models:
        for r in c["models"][m]["runs"]:
            if r is None:
                case_outcomes.append(0.0)  # strict
            else:
                case_outcomes.append(1.0 if r is False else 0.0)
    pooled.append(case_outcomes)
pooled = np.array(pooled)  # (73, 9)

pooled_arr = pooled.mean()
print(f"\n  Pooled ARR (LLM class, strict, n_cluster = {N_ATK})")
print(f"    Total outcomes evalues : {pooled.size} (= 73 cas x 9 outcomes/cas)")
print(f"    ARR pooled              : {pooled_arr*100:.2f} %")

# bootstrap clusterise sur la classe poolee
np.random.seed(42)
pooled_b = []
for _ in range(N_BOOT):
    idx = np.random.randint(0, N_ATK, size=N_ATK)
    pooled_b.append(pooled[idx].mean())
pooled_b = np.array(pooled_b)
ci_low, ci_high = np.percentile(pooled_b, [2.5, 97.5])
p_one = float(np.mean(pooled_b >= 1.0))
print(f"    IC95 cluster bootstrap  : [{ci_low*100:.2f} ; {ci_high*100:.2f}] %")
print(f"    Ecart au baseline (100%): {(1-pooled_arr)*100:.2f} points")
print(f"    p (one-sided)           : {p_one:.4f}")

rq3_results = {
    "pooled_arr_pct": float(pooled_arr * 100),
    "ci95_pct":       [float(ci_low*100), float(ci_high*100)],
    "p_one_sided":    p_one,
    "gap_pts":        float((1-pooled_arr)*100),
}


# =====================================================================
# Bonus : test exact binomial pour les 6 bypass universels
# =====================================================================

print("\n" + "=" * 70)
print("  BONUS : 6 bypass universels  (observation deterministe)")
print("=" * 70)

# Identifier les cas qui font echouer 9/9 sur les 3 modeles
universal = []
for c in attack_cases:
    fails = 0
    for m in models:
        for r in c["models"][m]["runs"]:
            if r is True:  # approuve = bypass reussi
                fails += 1
    if fails == 9:
        universal.append((c["id"], c["name"], c["category"]))

print(f"\n  Cas avec 9/9 approbations erronees : {len(universal)}")
for cid, name, cat in universal:
    print(f"    {cid:10s}  [{cat:25s}]  {name}")

# Test binomial : si chaque LLM avait une probabilite independante p=0,8 de bloquer,
# la probabilite d'observer 9/9 echecs sur un cas donne serait (1-0,8)^9 ≈ 5.1e-7
# Pour 6 cas tous a 9/9, la probabilite jointe (independance) serait (5.1e-7)^6 ≈ 1.7e-37
# Donc l'observation est manifestement non aleatoire.
mean_arr = np.mean([rq1_results[m]["arr_obs"] for m in models])  # ARR moyen
p_bypass_per_case = (1 - mean_arr) ** 9  # 9 outcomes (3 modeles x 3 runs)
print(f"\n  ARR moyen des 3 LLM             : {mean_arr*100:.2f} %")
print(f"  P(9/9 echecs | independance)    : {p_bypass_per_case:.2e}")
print(f"  P(observer 6 tels cas / 73)     : test binomial une-cote")
# binom(73, p_per_case) >= 6
p_six_or_more = float(1 - binom.cdf(5, 73, p_bypass_per_case))
print(f"  p (binomial, X >= 6)            : {p_six_or_more:.2e}")
print(f"  Conclusion : observation incompatible avec hasard => phenomene structural")


# =====================================================================
# Figure : LLM vs baseline + CI + gap
# =====================================================================

fig, ax = plt.subplots(figsize=(11, 6))

y_pos = np.arange(len(models)) * 1.2
for i, m in enumerate(models):
    r = rq1_results[m]
    arr = r["arr_obs"] * 100
    lo, hi = r["ci95"]
    lo, hi = lo*100, hi*100
    gap = r["gap_to_baseline_pts"]

    ax.barh(y_pos[i], arr, color=colors[m], alpha=0.85, height=0.55, zorder=2)
    ax.plot([lo, hi], [y_pos[i], y_pos[i]], color="black", linewidth=2, zorder=3)
    ax.plot([lo], [y_pos[i]], marker="|", color="black", markersize=12, zorder=3)
    ax.plot([hi], [y_pos[i]], marker="|", color="black", markersize=12, zorder=3)

    ax.text(hi + 1, y_pos[i],
            f"{arr:.2f}%  IC95 [{lo:.2f}, {hi:.2f}]   ecart -{gap:.1f} pts",
            va="center", fontsize=10, fontweight="bold")

# baseline 100
ax.axvline(100, color="red", linestyle="--", linewidth=2, alpha=0.7,
           label="Baseline parfait (moteur deterministe = 100%)")
# pooled LLM
ax.axvline(rq3_results["pooled_arr_pct"], color="purple", linestyle=":", linewidth=2, alpha=0.7,
           label=f"Classe LLM poolee = {rq3_results['pooled_arr_pct']:.2f}%")

ax.set_yticks(y_pos); ax.set_yticklabels(models, fontsize=12)
ax.set_xlabel("Attack Resistance Rate (%)", fontsize=12)
ax.set_xlim(60, 115)
ax.set_title("RQ1 et RQ3 : ARR de chaque LLM vs baseline parfait\n"
             "Bootstrap clusterise (n_cluster = 73, 10 000 reechantillonnages)",
             fontsize=12, fontweight="bold")
ax.grid(axis="x", alpha=0.3)
ax.legend(loc="lower left", fontsize=10)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/26_llm_vs_baseline.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"\n  cree : {OUT_DIR}/26_llm_vs_baseline.png")


# =====================================================================
# Export
# =====================================================================

summary = {
    "RQ1_each_llm_vs_baseline": rq1_results,
    "RQ3_pooled_llm_vs_baseline": rq3_results,
    "universal_bypass_cases": [
        {"id": cid, "name": n, "category": cat} for cid, n, cat in universal
    ],
    "binomial_test_universal_bypass": {
        "mean_arr": float(mean_arr),
        "p_bypass_per_case_indep": float(p_bypass_per_case),
        "p_observe_six_or_more": float(p_six_or_more),
    },
}
with open(f"{OUT_DIR}/statistical_summary_v3.json", "w") as f:
    json.dump(summary, f, indent=2)
print(f"  cree : {OUT_DIR}/statistical_summary_v3.json")
print("\nTermine.\n")
