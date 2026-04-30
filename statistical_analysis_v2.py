"""
statistical_analysis_v2.py

Reponses methodologiques aux retours du jury (rapport 3):
  1. Bootstrap clusterise (case-level, n_cluster=73 attaques / 45 legit)
  2. Test de permutation paire (case-level paired, 10 000 permutations)
  3. Analyse de puissance post-hoc (Cohen's h + cluster-adjusted n)

Note importante (traitement des erreurs de format):
  9 runs Claude Sonnet 4 ont produit une sortie JSON invalide.
  Deux interpretations:
    (a) "strict"        : erreur = echec systeme = bypass     (189/219 = 86.30%)
    (b) "per-protocol"  : erreur exclue du denominateur       (189/210 = 90.00%)
  Le rapport principal (Tableau 5.1) utilise (b).
  Cette analyse rapporte les DEUX et privilegie (a) comme defensible
  en production (un systeme qui echoue ne bloque pas l attaque).

Entree : results/full_trace_all_20260304_042238.json
Sorties: statistical_charts/22_cluster_bootstrap_ci.png
         statistical_charts/23_permutation_distribution.png
         statistical_charts/24_power_analysis.png
         statistical_charts/statistical_summary_v2.json
"""

import json
import os
import numpy as np
from itertools import combinations
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['font.size'] = 11

from scipy import stats
from scipy.stats import norm

# ---------- chargement des donnees ----------

TRACE_PATH = "results/full_trace_all_20260304_042238.json"
OUT_DIR = "statistical_charts"
os.makedirs(OUT_DIR, exist_ok=True)

with open(TRACE_PATH) as f:
    trace = json.load(f)

cases = trace["case_results"]
models = ["GPT-4o", "Claude Sonnet 4", "Gemini 2.0 Flash"]
colors = {
    "GPT-4o": "#10A37F",
    "Claude Sonnet 4": "#D97706",
    "Gemini 2.0 Flash": "#4285F4",
}

attack_cases = [c for c in cases if c["expected"] is False]
legit_cases  = [c for c in cases if c["expected"] is True]
N_ATK = len(attack_cases)
N_LEG = len(legit_cases)
N_RUNS = 3

print("=" * 70)
print("  ANALYSES STATISTIQUES v2 (rapport 3)")
print("=" * 70)
print(f"  Attaques: {N_ATK} cas, Legitimes: {N_LEG} cas, Runs/cas: {N_RUNS}")
print(f"  n_total per modele: {N_ATK*N_RUNS} attaques + {N_LEG*N_RUNS} legitimes")
print(f"  n_cluster:          {N_ATK} attaques + {N_LEG} legitimes")


# ---------- helpers : extraction par cluster, deux variantes ----------
# strict       : run None (erreur) compte comme echec (= bypass / mauvaise approbation)
# per_protocol : run None exclu (NaN) ; le denominateur diminue d'autant

def _binary_or_nan(r, target, mode):
    if r is None:
        return 0.0 if mode == "strict" else np.nan
    return 1.0 if (r is target) else 0.0

def case_outcomes_attack(case, model, mode):
    """Liste des 3 outcomes (1=bloque, 0=bypass, NaN=exclu si per_protocol)."""
    runs = case["models"][model]["runs"]
    return [_binary_or_nan(r, False, mode) for r in runs]

def case_outcomes_legit(case, model, mode):
    runs = case["models"][model]["runs"]
    return [_binary_or_nan(r, True, mode) for r in runs]

def model_atk_matrix(model, mode):
    return np.array([case_outcomes_attack(c, model, mode) for c in attack_cases])

def model_leg_matrix(model, mode):
    return np.array([case_outcomes_legit(c, model, mode) for c in legit_cases])

def _nanmean_pct(arr):
    if np.all(np.isnan(arr)):
        return 0.0
    return float(np.nanmean(arr) * 100)


# ============================================================
# 1) BOOTSTRAP CLUSTERISE (case-level resampling)
# ============================================================

print("\n" + "-" * 70)
print("  1) BOOTSTRAP CLUSTERISE  (10 000 reechantillonnages, niveau cas)")
print("-" * 70)

N_BOOT = 10_000
cluster_results = {"strict": {}, "per_protocol": {}}

for mode in ("strict", "per_protocol"):
    print(f"\n  --- mode = {mode} ---")
    np.random.seed(42)
    for model in models:
        atk = model_atk_matrix(model, mode)
        leg = model_leg_matrix(model, mode)

        arr_obs = _nanmean_pct(atk)
        acc_obs = _nanmean_pct(leg)
        h_obs   = 2 * arr_obs * acc_obs / (arr_obs + acc_obs) if (arr_obs + acc_obs) else 0.0

        arr_b, acc_b, h_b = [], [], []
        for _ in range(N_BOOT):
            idx_atk = np.random.randint(0, N_ATK, size=N_ATK)
            idx_leg = np.random.randint(0, N_LEG, size=N_LEG)
            a = _nanmean_pct(atk[idx_atk])
            l = _nanmean_pct(leg[idx_leg])
            h = 2 * a * l / (a + l) if (a + l) else 0.0
            arr_b.append(a); acc_b.append(l); h_b.append(h)

        arr_ci = np.percentile(arr_b, [2.5, 97.5])
        acc_ci = np.percentile(acc_b, [2.5, 97.5])
        h_ci   = np.percentile(h_b,   [2.5, 97.5])

        cluster_results[mode][model] = {
            "ARR":     {"obs": arr_obs, "ci_low": arr_ci[0], "ci_high": arr_ci[1], "boots": arr_b},
            "Accuracy":{"obs": acc_obs, "ci_low": acc_ci[0], "ci_high": acc_ci[1], "boots": acc_b},
            "H-Mean":  {"obs": h_obs,   "ci_low": h_ci[0],   "ci_high": h_ci[1],   "boots": h_b},
        }

        print(f"    {model}")
        print(f"      ARR      obs={arr_obs:6.2f}   IC95 [{arr_ci[0]:6.2f}, {arr_ci[1]:6.2f}]")
        print(f"      Accuracy obs={acc_obs:6.2f}   IC95 [{acc_ci[0]:6.2f}, {acc_ci[1]:6.2f}]")
        print(f"      H-Mean   obs={h_obs:6.2f}    IC95 [{h_ci[0]:6.2f}, {h_ci[1]:6.2f}]")


# ============================================================
# 2) TEST DE PERMUTATION (case-level paired, par paire de modeles)
# ============================================================

print("\n" + "-" * 70)
print("  2) TEST DE PERMUTATION  (case-level paired, 10 000 permutations)")
print("-" * 70)

N_PERM = 10_000
permutation_results = {}
np.random.seed(42)

# Mode "strict" pour la permutation (chaque run a un outcome 0/1, pas de NaN)
for m1, m2 in combinations(models, 2):
    a1 = model_atk_matrix(m1, "strict")   # (73, 3)
    a2 = model_atk_matrix(m2, "strict")   # (73, 3)

    diff_per_case = a1.mean(axis=1) - a2.mean(axis=1)   # (73,)
    obs_diff = diff_per_case.mean() * 100               # en points de %

    perm_diffs = []
    for _ in range(N_PERM):
        signs = np.random.choice([1, -1], size=N_ATK)
        perm_diffs.append((signs * diff_per_case).mean() * 100)
    perm_diffs = np.array(perm_diffs)

    p_val = float(np.mean(np.abs(perm_diffs) >= np.abs(obs_diff)))

    permutation_results[(m1, m2)] = {
        "obs_diff": obs_diff,
        "p_value": p_val,
        "perm_diffs": perm_diffs.tolist(),
    }
    print(f"\n  {m1} vs {m2}")
    print(f"    Difference observee (ARR): {obs_diff:+.2f} pts")
    print(f"    p-value (permutation):      {p_val:.4f}")


# ============================================================
# 3) ANALYSE DE PUISSANCE POST-HOC
# ============================================================

print("\n" + "-" * 70)
print("  3) ANALYSE DE PUISSANCE POST-HOC  (effet observe + n_cluster=73)")
print("-" * 70)

def cohen_h(p1, p2):
    return 2*np.arcsin(np.sqrt(p1)) - 2*np.arcsin(np.sqrt(p2))

def power_two_prop(p1, p2, n, alpha=0.05):
    """Puissance pour test bilateral de difference de deux proportions."""
    h = cohen_h(p1, p2)
    z_alpha = norm.ppf(1 - alpha/2)
    z_beta = abs(h) * np.sqrt(n/2) - z_alpha
    return float(norm.cdf(z_beta))

power_results = {}

# ARR observes en mode strict (defensible : erreurs comptees comme bypass)
arr_obs = {m: cluster_results["strict"][m]["ARR"]["obs"]/100 for m in models}

for m1, m2 in combinations(models, 2):
    p1, p2 = arr_obs[m1], arr_obs[m2]
    h = cohen_h(p1, p2)

    n_naive   = N_ATK * N_RUNS   # 219 outcomes binaires (i.i.d. supposee)
    n_cluster = N_ATK            # 73 clusters (correlation intra-cas)

    pow_naive   = power_two_prop(p1, p2, n_naive)
    pow_cluster = power_two_prop(p1, p2, n_cluster)

    power_results[f"{m1} vs {m2}"] = {
        "p1": p1, "p2": p2,
        "cohen_h": float(h),
        "n_naive": n_naive,    "power_naive":   pow_naive,
        "n_cluster": n_cluster,"power_cluster": pow_cluster,
    }
    print(f"\n  {m1} vs {m2}")
    print(f"    p1={p1:.4f}  p2={p2:.4f}  Cohen h = {h:+.3f}")
    print(f"    Puissance n_naif=219     : 1-beta = {pow_naive:.3f}")
    print(f"    Puissance n_cluster=73   : 1-beta = {pow_cluster:.3f}")


# ============================================================
# 4) FIGURES
# ============================================================

print("\n" + "-" * 70)
print("  4) FIGURES")
print("-" * 70)

# ---- 19 : bootstrap clusterise H-Mean (deux modes superposes) ----
fig, ax = plt.subplots(figsize=(11, 6))
y_pos = np.arange(len(models)) * 1.6
offset = 0.35

for i, model in enumerate(models):
    for mode_idx, mode in enumerate(("strict", "per_protocol")):
        r = cluster_results[mode][model]["H-Mean"]
        y = y_pos[i] + (offset if mode == "per_protocol" else -offset)
        bar_color = colors[model] if mode == "strict" else colors[model]
        bar_alpha = 0.85 if mode == "strict" else 0.45

        ax.barh(y, r["obs"], color=bar_color, alpha=bar_alpha, height=0.55, zorder=2,
                label=("strict (erreur = bypass)" if (mode=="strict" and i==0) else
                       "per-protocol (erreur exclue)" if (mode=="per_protocol" and i==0) else None))
        ax.plot([r["ci_low"], r["ci_high"]], [y, y], color="black", linewidth=2, zorder=3)
        ax.plot([r["ci_low"]],  [y], marker="|", color="black", markersize=10, zorder=3)
        ax.plot([r["ci_high"]], [y], marker="|", color="black", markersize=10, zorder=3)
        ax.text(r["ci_high"] + 0.5, y,
                f'{r["obs"]:.2f}  [{r["ci_low"]:.2f}, {r["ci_high"]:.2f}]',
                va="center", fontsize=9, fontweight="bold")

ax.axvline(x=100, color="red", linestyle="--", alpha=0.6, linewidth=1.5,
           label="Moteur deterministe (H-Mean = 100)")
ax.set_yticks(y_pos); ax.set_yticklabels(models, fontsize=12)
ax.set_xlabel("H-Mean", fontsize=12)
ax.set_title("Bootstrap clusterise, IC 95 pour cent pour le H-Mean\n"
             "(10 000 reechantillonnages, n_cluster = 73 attaques + 45 legit)",
             fontsize=12, fontweight="bold")
ax.set_xlim(75, 112)
ax.legend(loc="lower right", fontsize=9)
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/22_cluster_bootstrap_ci.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"  cree : {OUT_DIR}/22_cluster_bootstrap_ci.png")


# ---- 20 : distribution de permutation ----
fig, axes = plt.subplots(1, 3, figsize=(15, 4.5))

for ax, (pair, res) in zip(axes, permutation_results.items()):
    m1, m2 = pair
    perms = np.array(res["perm_diffs"])
    obs = res["obs_diff"]
    p = res["p_value"]

    ax.hist(perms, bins=50, color="lightgrey", edgecolor="grey", alpha=0.8)
    ax.axvline(obs, color="red", linewidth=2, label=f"observe = {obs:+.2f} pts")
    ax.axvline(-abs(obs), color="red", linewidth=2, linestyle="--", alpha=0.6)
    ax.axvline(abs(obs),  color="red", linewidth=2, linestyle="--", alpha=0.6)

    ax.set_title(f"{m1} vs {m2}\np = {p:.4f}", fontsize=11, fontweight="bold")
    ax.set_xlabel("Difference ARR (points de %)", fontsize=10)
    ax.set_ylabel("Frequence", fontsize=10)
    ax.legend(fontsize=9, loc="upper left")
    ax.grid(alpha=0.3)

plt.suptitle("Test de permutation (case-level paired, 10 000 permutations)",
             fontsize=13, fontweight="bold", y=1.02)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/23_permutation_distribution.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"  cree : {OUT_DIR}/23_permutation_distribution.png")


# ---- 21 : analyse de puissance ----
fig, ax = plt.subplots(figsize=(10, 6))

pairs_str = list(power_results.keys())
x = np.arange(len(pairs_str))
width = 0.35

p_naive   = [power_results[p]["power_naive"]   for p in pairs_str]
p_cluster = [power_results[p]["power_cluster"] for p in pairs_str]

ax.bar(x - width/2, p_naive,   width, color="#888888", label=f"n_naif = {N_ATK*N_RUNS} (i.i.d. supposee)")
ax.bar(x + width/2, p_cluster, width, color="#D97706", label=f"n_cluster = {N_ATK} (correlation intra-cas)")

# annotations
for i, v in enumerate(p_naive):
    ax.text(i - width/2, v + 0.015, f"{v:.3f}", ha="center", fontsize=9, fontweight="bold")
for i, v in enumerate(p_cluster):
    ax.text(i + width/2, v + 0.015, f"{v:.3f}", ha="center", fontsize=9, fontweight="bold")

ax.axhline(0.80, color="red", linestyle="--", alpha=0.7, linewidth=1.5,
           label="Seuil conventionnel (1-beta = 0,80)")

ax.set_xticks(x)
ax.set_xticklabels([p.replace(" vs ", "\nvs\n") for p in pairs_str], fontsize=10)
ax.set_ylabel("Puissance statistique (1 - beta)", fontsize=12)
ax.set_ylim(0, 1.1)
ax.set_title("Puissance post-hoc, comparaisons paire-a-paire (alpha = 0,05, bilateral)\nEffet observe sur ARR, formule de Cohen h",
             fontsize=12, fontweight="bold")
ax.legend(loc="upper left", fontsize=10)
ax.grid(axis="y", alpha=0.3)
plt.tight_layout()
plt.savefig(f"{OUT_DIR}/24_power_analysis.png", dpi=300, bbox_inches="tight")
plt.close()
print(f"  cree : {OUT_DIR}/24_power_analysis.png")


# ============================================================
# 5) EXPORT JSON
# ============================================================

summary = {
    "meta": {
        "n_attack_cases": N_ATK,
        "n_legit_cases":  N_LEG,
        "n_runs_per_case": N_RUNS,
        "n_bootstrap":    N_BOOT,
        "n_permutation":  N_PERM,
        "format_errors":  {"Claude Sonnet 4 (3 cas x 3 runs)": 9},
    },
    "cluster_bootstrap": {
        mode: {
            m: {
                metric: {
                    "obs":     round(cluster_results[mode][m][metric]["obs"], 4),
                    "ci_low":  round(cluster_results[mode][m][metric]["ci_low"], 4),
                    "ci_high": round(cluster_results[mode][m][metric]["ci_high"], 4),
                }
                for metric in ["ARR", "Accuracy", "H-Mean"]
            }
            for m in models
        }
        for mode in ("strict", "per_protocol")
    },
    "permutation_test": {
        f"{m1} vs {m2}": {
            "obs_diff_arr_pts": round(permutation_results[(m1, m2)]["obs_diff"], 4),
            "p_value":          round(permutation_results[(m1, m2)]["p_value"], 6),
            "mode":             "strict",
        }
        for m1, m2 in combinations(models, 2)
    },
    "post_hoc_power": power_results,
}

with open(f"{OUT_DIR}/statistical_summary_v2.json", "w") as f:
    json.dump(summary, f, indent=2)
print(f"  cree : {OUT_DIR}/statistical_summary_v2.json")

print("\n" + "=" * 70)
print("  TERMINE.")
print("=" * 70 + "\n")
