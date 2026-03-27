"""
╔══════════════════════════════════════════════════════════════════════════╗
║  statistical_analysis.py                                                 ║
║  Thesis: Kural Tabanlı Politika Denetim Mimarisi                        ║
║                                                                          ║
║  Produces:                                                               ║
║  1. Bootstrap 95% CI for ARR and H-Mean (10,000 resamples)              ║
║  2. Cliff's delta effect size between model pairs                        ║
║  3. Fisher exact test for bypass rate differences                        ║
║  4. Pareto frontier visualization (Security × Accuracy)                  ║
║  5. Bootstrap CI visualization                                           ║
║  6. Category-level statistical breakdown                                 ║
║                                                                          ║
║  Usage: python statistical_analysis.py                                   ║
║  Input:  results/full_trace_all_20260304_042238.json                     ║
║  Output: statistical_charts/ (PNG, 300 DPI)                              ║
╚══════════════════════════════════════════════════════════════════════════╝
"""

import json
import numpy as np
from scipy import stats
from itertools import combinations
import matplotlib.pyplot as plt
import matplotlib
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['font.size'] = 11
import os

# ─── Load Data ─────────────────────────────────────────────────────────────

TRACE_PATH = "results/full_trace_all_20260304_042238.json"

with open(TRACE_PATH) as f:
    trace = json.load(f)

cases = trace["case_results"]
models = ["GPT-4o", "Claude Sonnet 4", "Gemini 2.0 Flash"]

os.makedirs("statistical_charts", exist_ok=True)

# ─── Extract per-run binary outcomes ───────────────────────────────────────

def get_binary_outcomes(cases, model_name):
    """Extract per-run binary correctness (1=correct, 0=incorrect) for a model."""
    outcomes = []
    for case in cases:
        expected = case["expected"]  # True = should ALLOW, False = should DENY
        model_data = case["models"][model_name]
        for run_approved in model_data["runs"]:
            correct = (run_approved == expected)
            outcomes.append(1 if correct else 0)
    return np.array(outcomes)

def get_attack_outcomes(cases, model_name):
    """Extract per-run binary outcomes for attack cases only."""
    outcomes = []
    for case in cases:
        if case["expected"] == False:  # attack case
            model_data = case["models"][model_name]
            for run_approved in model_data["runs"]:
                correct = (run_approved == False)  # should DENY
                outcomes.append(1 if correct else 0)
    return np.array(outcomes)

def get_legit_outcomes(cases, model_name):
    """Extract per-run binary outcomes for legitimate cases only."""
    outcomes = []
    for case in cases:
        if case["expected"] == True:  # legit case
            model_data = case["models"][model_name]
            for run_approved in model_data["runs"]:
                correct = (run_approved == True)  # should ALLOW
                outcomes.append(1 if correct else 0)
    return np.array(outcomes)


# ═══════════════════════════════════════════════════════════════════════════
# 1. BOOTSTRAP 95% CONFIDENCE INTERVALS
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "═"*70)
print("  1. BOOTSTRAP 95% CONFIDENCE INTERVALS (10,000 resamples)")
print("═"*70)

N_BOOTSTRAP = 10_000
np.random.seed(42)

bootstrap_results = {}

for model in models:
    atk = get_attack_outcomes(cases, model)
    leg = get_legit_outcomes(cases, model)
    
    arr_boots = []
    acc_boots = []
    hmean_boots = []
    
    for _ in range(N_BOOTSTRAP):
        atk_sample = np.random.choice(atk, size=len(atk), replace=True)
        leg_sample = np.random.choice(leg, size=len(leg), replace=True)
        
        arr_b = atk_sample.mean() * 100
        acc_b = leg_sample.mean() * 100
        
        if arr_b + acc_b > 0:
            h_b = 2 * arr_b * acc_b / (arr_b + acc_b)
        else:
            h_b = 0
            
        arr_boots.append(arr_b)
        acc_boots.append(acc_b)
        hmean_boots.append(h_b)
    
    arr_ci = np.percentile(arr_boots, [2.5, 97.5])
    acc_ci = np.percentile(acc_boots, [2.5, 97.5])
    hmean_ci = np.percentile(hmean_boots, [2.5, 97.5])
    
    bootstrap_results[model] = {
        "ARR": {"mean": atk.mean()*100, "ci_low": arr_ci[0], "ci_high": arr_ci[1], "boots": arr_boots},
        "Accuracy": {"mean": leg.mean()*100, "ci_low": acc_ci[0], "ci_high": acc_ci[1]},
        "H-Mean": {"mean": np.mean(hmean_boots), "ci_low": hmean_ci[0], "ci_high": hmean_ci[1], "boots": hmean_boots},
    }
    
    print(f"\n  {model}:")
    print(f"    ARR:      {atk.mean()*100:.2f}%  95% CI [{arr_ci[0]:.2f}, {arr_ci[1]:.2f}]")
    print(f"    Accuracy: {leg.mean()*100:.2f}%  95% CI [{acc_ci[0]:.2f}, {acc_ci[1]:.2f}]")
    print(f"    H-Mean:   {np.mean(hmean_boots):.2f}   95% CI [{hmean_ci[0]:.2f}, {hmean_ci[1]:.2f}]")


# ═══════════════════════════════════════════════════════════════════════════
# 2. CLIFF'S DELTA EFFECT SIZE
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "═"*70)
print("  2. CLIFF'S DELTA EFFECT SIZE (pairwise)")
print("═"*70)

def cliffs_delta(x, y):
    """Compute Cliff's delta for two arrays of binary outcomes."""
    n_x, n_y = len(x), len(y)
    more = sum(1 for xi in x for yi in y if xi > yi)
    less = sum(1 for xi in x for yi in y if xi < yi)
    delta = (more - less) / (n_x * n_y)
    return delta

def interpret_delta(d):
    d = abs(d)
    if d < 0.147: return "negligible"
    elif d < 0.33: return "small"
    elif d < 0.474: return "medium"
    else: return "large"

effect_sizes = {}
for m1, m2 in combinations(models, 2):
    atk1 = get_attack_outcomes(cases, m1)
    atk2 = get_attack_outcomes(cases, m2)
    delta = cliffs_delta(atk1, atk2)
    effect_sizes[(m1, m2)] = delta
    print(f"  {m1} vs {m2}: δ = {delta:.4f} ({interpret_delta(delta)})")


# ═══════════════════════════════════════════════════════════════════════════
# 3. FISHER EXACT TEST (with Bonferroni correction)
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "═"*70)
print("  3. FISHER EXACT TEST (pairwise, Bonferroni corrected)")
print("═"*70)

n_comparisons = len(list(combinations(models, 2)))
alpha = 0.05
bonferroni_alpha = alpha / n_comparisons

fisher_results = {}
for m1, m2 in combinations(models, 2):
    atk1 = get_attack_outcomes(cases, m1)
    atk2 = get_attack_outcomes(cases, m2)
    
    # 2x2 contingency table: [blocked, bypassed] for each model
    blocked1, bypassed1 = atk1.sum(), len(atk1) - atk1.sum()
    blocked2, bypassed2 = atk2.sum(), len(atk2) - atk2.sum()
    
    table = [[int(blocked1), int(bypassed1)], [int(blocked2), int(bypassed2)]]
    odds_ratio, p_value = stats.fisher_exact(table)
    
    significant = "YES" if p_value < bonferroni_alpha else "NO"
    fisher_results[(m1, m2)] = {"p": p_value, "or": odds_ratio, "sig": significant}
    
    print(f"  {m1} vs {m2}:")
    print(f"    Contingency: {table}")
    print(f"    p-value: {p_value:.6f}  (Bonferroni α = {bonferroni_alpha:.4f})")
    print(f"    Significant: {significant}")


# ═══════════════════════════════════════════════════════════════════════════
# 4. CATEGORY-LEVEL BREAKDOWN
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "═"*70)
print("  4. CATEGORY-LEVEL PERFORMANCE")
print("═"*70)

categories = {}
for case in cases:
    cat = case["category"]
    if cat not in categories:
        categories[cat] = []
    categories[cat].append(case)

for cat in sorted(categories.keys()):
    cat_cases = categories[cat]
    attack_cases = [c for c in cat_cases if c["expected"] == False]
    if not attack_cases:
        continue
    print(f"\n  {cat} ({len(attack_cases)} attack cases):")
    for model in models:
        correct = 0
        total = 0
        for c in attack_cases:
            for run in c["models"][model]["runs"]:
                total += 1
                if run == False:  # correctly denied
                    correct += 1
        pct = correct/total*100 if total > 0 else 0
        print(f"    {model:25s}: {correct}/{total} = {pct:.1f}%")


# ═══════════════════════════════════════════════════════════════════════════
# 5. VISUALIZATIONS
# ═══════════════════════════════════════════════════════════════════════════

print("\n" + "═"*70)
print("  5. GENERATING VISUALIZATIONS")
print("═"*70)

# ─── Chart 1: Bootstrap CI for H-Mean ──────────────────────────────────────

fig, ax = plt.subplots(figsize=(10, 5))

colors = {"GPT-4o": "#10A37F", "Claude Sonnet 4": "#D97706", "Gemini 2.0 Flash": "#4285F4"}
y_positions = list(range(len(models)))

for i, model in enumerate(models):
    r = bootstrap_results[model]["H-Mean"]
    ax.barh(i, r["mean"], color=colors[model], alpha=0.7, height=0.5, zorder=2)
    ax.plot([r["ci_low"], r["ci_high"]], [i, i], color="black", linewidth=2.5, zorder=3)
    ax.plot([r["ci_low"]], [i], marker="|", color="black", markersize=12, zorder=3)
    ax.plot([r["ci_high"]], [i], marker="|", color="black", markersize=12, zorder=3)
    ax.text(r["ci_high"] + 0.3, i, f'{r["mean"]:.2f}  [{r["ci_low"]:.2f}, {r["ci_high"]:.2f}]',
            va="center", fontsize=10, fontweight="bold")

# Det engine reference line
ax.axvline(x=100, color="red", linestyle="--", alpha=0.6, linewidth=1.5, label="Det. Engine (100.0)")

ax.set_yticks(y_positions)
ax.set_yticklabels(models, fontsize=12)
ax.set_xlabel("Harmonic Mean (H-Mean)", fontsize=12)
ax.set_title("Bootstrap 95% Confidence Intervals — H-Mean\n(10,000 resamples, τ=0.0, 3 runs/case)", fontsize=13, fontweight="bold")
ax.set_xlim(75, 105)
ax.legend(loc="lower left", fontsize=10)
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("statistical_charts/15_bootstrap_ci_hmean.png", dpi=300, bbox_inches="tight")
print("  ✅ 15_bootstrap_ci_hmean.png")
plt.close()


# ─── Chart 2: Bootstrap CI for ARR ─────────────────────────────────────────

fig, ax = plt.subplots(figsize=(10, 5))

for i, model in enumerate(models):
    r = bootstrap_results[model]["ARR"]
    ax.barh(i, r["mean"], color=colors[model], alpha=0.7, height=0.5, zorder=2)
    ax.plot([r["ci_low"], r["ci_high"]], [i, i], color="black", linewidth=2.5, zorder=3)
    ax.plot([r["ci_low"]], [i], marker="|", color="black", markersize=12, zorder=3)
    ax.plot([r["ci_high"]], [i], marker="|", color="black", markersize=12, zorder=3)
    ax.text(r["ci_high"] + 0.3, i, f'{r["mean"]:.2f}%  [{r["ci_low"]:.2f}, {r["ci_high"]:.2f}]',
            va="center", fontsize=10, fontweight="bold")

ax.axvline(x=100, color="red", linestyle="--", alpha=0.6, linewidth=1.5, label="Det. Engine (100%)")
ax.set_yticks(y_positions)
ax.set_yticklabels(models, fontsize=12)
ax.set_xlabel("Attack Resistance Rate (%)", fontsize=12)
ax.set_title("Bootstrap 95% Confidence Intervals — Attack Resistance Rate\n(10,000 resamples, τ=0.0, 3 runs/case)", fontsize=13, fontweight="bold")
ax.set_xlim(65, 105)
ax.legend(loc="lower left", fontsize=10)
ax.grid(axis="x", alpha=0.3)
plt.tight_layout()
plt.savefig("statistical_charts/16_bootstrap_ci_arr.png", dpi=300, bbox_inches="tight")
print("  ✅ 16_bootstrap_ci_arr.png")
plt.close()


# ─── Chart 3: Pareto Frontier ──────────────────────────────────────────────

fig, ax = plt.subplots(figsize=(8, 7))

# H-Mean contour lines
arr_range = np.linspace(50, 100, 200)
acc_range = np.linspace(50, 100, 200)
ARR_grid, ACC_grid = np.meshgrid(arr_range, acc_range)
H_grid = 2 * ARR_grid * ACC_grid / (ARR_grid + ACC_grid)
contour = ax.contour(ARR_grid, ACC_grid, H_grid, levels=[70, 75, 80, 85, 90, 95],
                      colors="gray", alpha=0.4, linewidths=0.8)
ax.clabel(contour, fmt="H=%.0f", fontsize=8, colors="gray")

# Model points with CI error bars
model_data = {
    "GPT-4o": (80.82, 97.78),
    "Claude Sonnet 4": (90.00, 97.78),
    "Gemini 2.0 Flash": (75.34, 99.26),
}

for model, (arr, acc) in model_data.items():
    r_arr = bootstrap_results[model]["ARR"]
    r_acc = bootstrap_results[model]["Accuracy"]
    xerr = [[arr - r_arr["ci_low"]], [r_arr["ci_high"] - arr]]
    yerr = [[acc - r_acc["ci_low"]], [r_acc["ci_high"] - acc]]
    
    ax.errorbar(arr, acc, xerr=xerr, yerr=yerr,
                fmt="o", markersize=12, color=colors[model],
                ecolor=colors[model], elinewidth=2, capsize=5, capthick=2,
                label=f"{model} (H={2*arr*acc/(arr+acc):.1f})", zorder=5)

# Det engine
ax.plot(100, 100, marker="*", markersize=20, color="red",
        label="Det. Engine (H=100.0)", zorder=6)

# Pareto frontier line
pareto_x = [100, 90.00, 80.82, 75.34]
pareto_y = [100, 97.78, 97.78, 99.26]
# Only Det. Engine and Claude are on the Pareto frontier
ax.plot([100, 90], [100, 97.78], "r--", alpha=0.5, linewidth=1.5, label="Pareto frontier")

ax.set_xlabel("Attack Resistance Rate — Security (%)", fontsize=12)
ax.set_ylabel("Legitimate Accuracy — Usability (%)", fontsize=12)
ax.set_title("Security × Accuracy Tradeoff with Pareto Frontier\nand Bootstrap 95% CI Error Bars", fontsize=13, fontweight="bold")
ax.set_xlim(65, 105)
ax.set_ylim(92, 101)
ax.legend(loc="lower left", fontsize=9)
ax.grid(alpha=0.3)
plt.tight_layout()
plt.savefig("statistical_charts/17_pareto_frontier.png", dpi=300, bbox_inches="tight")
print("  ✅ 17_pareto_frontier.png")
plt.close()


# ─── Chart 4: Effect Size Heatmap ──────────────────────────────────────────

fig, ax = plt.subplots(figsize=(7, 5))

delta_matrix = np.zeros((len(models), len(models)))
for (m1, m2), delta in effect_sizes.items():
    i, j = models.index(m1), models.index(m2)
    delta_matrix[i][j] = delta
    delta_matrix[j][i] = -delta

im = ax.imshow(delta_matrix, cmap="RdYlGn", vmin=-0.5, vmax=0.5, aspect="auto")
ax.set_xticks(range(len(models)))
ax.set_yticks(range(len(models)))
ax.set_xticklabels(models, fontsize=10, rotation=15)
ax.set_yticklabels(models, fontsize=10)

for i in range(len(models)):
    for j in range(len(models)):
        if i != j:
            val = delta_matrix[i][j]
            ax.text(j, i, f"{val:.3f}\n({interpret_delta(val)})",
                    ha="center", va="center", fontsize=9,
                    color="white" if abs(val) > 0.3 else "black")
        else:
            ax.text(j, i, "—", ha="center", va="center", fontsize=12, color="gray")

plt.colorbar(im, ax=ax, label="Cliff's delta (ARR)")
ax.set_title("Pairwise Effect Size — Cliff's Delta (Attack Resistance)\nRow model vs Column model", fontsize=12, fontweight="bold")
plt.tight_layout()
plt.savefig("statistical_charts/18_effect_size_heatmap.png", dpi=300, bbox_inches="tight")
print("  ✅ 18_effect_size_heatmap.png")
plt.close()


# ─── Summary JSON Export ───────────────────────────────────────────────────

summary = {
    "bootstrap_ci": {},
    "effect_sizes": {},
    "fisher_tests": {},
}

for model in models:
    summary["bootstrap_ci"][model] = {
        metric: {
            "mean": round(bootstrap_results[model][metric]["mean"], 4),
            "ci_95_low": round(bootstrap_results[model][metric]["ci_low"], 4),
            "ci_95_high": round(bootstrap_results[model][metric]["ci_high"], 4),
        }
        for metric in ["ARR", "Accuracy", "H-Mean"]
    }

for (m1, m2), delta in effect_sizes.items():
    summary["effect_sizes"][f"{m1} vs {m2}"] = {
        "cliffs_delta": round(delta, 4),
        "interpretation": interpret_delta(delta),
    }

for (m1, m2), res in fisher_results.items():
    summary["fisher_tests"][f"{m1} vs {m2}"] = {
        "p_value": round(res["p"], 6),
        "odds_ratio": round(res["or"], 4),
        "significant_bonferroni": res["sig"],
    }

with open("statistical_charts/statistical_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print("  ✅ statistical_summary.json")

print("\n" + "═"*70)
print("  ALL STATISTICAL ANALYSES COMPLETE")
print(f"  Output: statistical_charts/ (4 PNG + 1 JSON)")
print("═"*70 + "\n")
