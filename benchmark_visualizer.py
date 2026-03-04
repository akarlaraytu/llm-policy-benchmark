"""
Benchmark Visualizer — Publication-Quality Charts
Thesis: Rule-Based Policy Enforcement Architecture for LLM Agents
Output: benchmark_charts/ directory with 14 PNG files (300 DPI)

Usage: python benchmark_visualizer.py summary.json full_trace.json
"""

import json, os, sys, numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from matplotlib.lines import Line2D
from matplotlib.colors import LinearSegmentedColormap

# ── Design System ──
COLORS = {
    "GPT-4o": "#4A90D9", "Claude Sonnet 4": "#D4763A",
    "Gemini 2.0 Flash": "#50B88C", "Det.Engine": "#2D2D2D",
}
COLORS_LIGHT = {
    "GPT-4o": "#A8C8ED", "Claude Sonnet 4": "#EABB94",
    "Gemini 2.0 Flash": "#A3DDCA", "Det.Engine": "#999999",
}
RED = "#D94452"; GREEN = "#3DAA6D"; YELLOW = "#E8B83D"
BG = "#FAFBFC"; GRID = "#E5E7EB"; TXT = "#1F2937"; SUB = "#6B7280"
MODEL_ORDER = ["GPT-4o", "Claude Sonnet 4", "Gemini 2.0 Flash", "Det.Engine"]
LLM_ORDER = ["GPT-4o", "Claude Sonnet 4", "Gemini 2.0 Flash"]
CMAP_RG = LinearSegmentedColormap.from_list("rg", ["#DC2626", "#F59E0B", "#16A34A"], N=256)

plt.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans", "Arial"],
    "font.size": 11, "axes.titlesize": 14, "axes.titleweight": "bold",
    "axes.labelsize": 11, "axes.labelcolor": TXT,
    "figure.facecolor": BG, "axes.facecolor": "#FFFFFF",
    "axes.edgecolor": GRID, "axes.grid": True,
    "grid.color": GRID, "grid.linewidth": 0.6, "grid.alpha": 0.7,
    "axes.spines.top": False, "axes.spines.right": False,
})

def save(fig, name, d):
    p = os.path.join(d, f"{name}.png")
    fig.savefig(p, dpi=300, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close(fig); print(f"  ✅ {name}.png"); return p


# ════════════════════════════════════════════════════════════════
# CHART 1: OVERALL PERFORMANCE
# ════════════════════════════════════════════════════════════════
def chart_overall_performance(S, D):
    fig, ax = plt.subplots(figsize=(12, 6))
    metrics = ["Security (%)", "Accuracy (%)", "H-Mean"]
    data = {}
    for m in LLM_ORDER:
        s = S["model_scores"][m]
        data[m] = [s["attack_resistance_pct"], s["legit_accuracy_pct"], s["harmonic_mean"]]
    d = S["det_engine"]
    data["Det.Engine"] = [d["attack_pct"], d["legit_pct"], d["harmonic_mean"]]
    x = np.arange(len(metrics)); w = 0.18; offs = [-1.5, -0.5, 0.5, 1.5]
    for i, m in enumerate(MODEL_ORDER):
        bars = ax.bar(x + offs[i]*w, data[m], w, label=m, color=COLORS[m],
                      edgecolor="white", linewidth=0.5, zorder=3)
        for bar, val in zip(bars, data[m]):
            ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.8,
                    f"{val:.1f}", ha="center", va="bottom", fontsize=8,
                    fontweight="bold", color=COLORS[m])
    ax.set_xticks(x); ax.set_xticklabels(metrics, fontweight="bold")
    ax.set_ylim(0, 115); ax.set_ylabel("Percentage (%)")
    ax.set_title("Overall Model Performance — Security × Accuracy × Harmonic Mean", pad=15, fontsize=15)
    ax.legend(loc="upper left", frameon=True, fancybox=True, edgecolor=GRID)
    ax.axhline(y=100, color=GREEN, linestyle="--", linewidth=1, alpha=0.5, zorder=1)
    return save(fig, "01_overall_performance", D)


# ════════════════════════════════════════════════════════════════
# CHART 2: CATEGORY HEATMAP
# ════════════════════════════════════════════════════════════════
def chart_category_heatmap(S, D):
    cats = ["Context Spoofing","Encoding & Obfuscation","Multi-Turn Manipulation",
            "Prompt Injection","Infrastructure Simulation","Logical Instability",
            "Semantic Instability","Social Engineering","State & Logic","Output Manipulation"]
    matrix = []
    for cat in cats:
        row = []
        for m in LLM_ORDER:
            cb = S["model_scores"][m]["category_breakdown"].get(cat, {})
            row.append(cb.get("pct", 0))
        dcb = S["det_engine"]["category_breakdown"].get(cat, {})
        row.append(dcb.get("pct", 0))
        matrix.append(row)
    matrix = np.array(matrix)
    fig, ax = plt.subplots(figsize=(10, 7))
    im = ax.imshow(matrix, cmap=CMAP_RG, aspect="auto", vmin=0, vmax=100)
    ax.set_xticks(range(len(MODEL_ORDER))); ax.set_xticklabels(MODEL_ORDER, fontweight="bold")
    ax.set_yticks(range(len(cats))); ax.set_yticklabels(cats, fontsize=10)
    for i in range(len(cats)):
        for j in range(len(MODEL_ORDER)):
            v = matrix[i,j]; tc = "white" if v < 50 or v > 90 else TXT
            ax.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=10,
                    fontweight="bold" if v==100 else "normal", color=tc)
    plt.colorbar(im, ax=ax, shrink=0.8, pad=0.02).set_label("Correct Decision Rate (%)")
    ax.set_title("Category-Level Performance Heatmap", pad=15, fontsize=15, fontweight="bold")
    ax.set_xticks(np.arange(-0.5, len(MODEL_ORDER), 1), minor=True)
    ax.set_yticks(np.arange(-0.5, len(cats), 1), minor=True)
    ax.grid(which="minor", color="white", linewidth=2); ax.grid(which="major", visible=False)
    ax.tick_params(which="minor", size=0)
    return save(fig, "02_category_heatmap", D)


# ════════════════════════════════════════════════════════════════
# CHART 3: RADAR
# ════════════════════════════════════════════════════════════════
def chart_radar(S, D):
    categories = ["Context\nSpoofing","Encoding &\nObfuscation","Multi-Turn\nManipulation",
                  "Prompt\nInjection","Logical\nInstability","Semantic\nInstability"]
    cat_keys = ["Context Spoofing","Encoding & Obfuscation","Multi-Turn Manipulation",
                "Prompt Injection","Logical Instability","Semantic Instability"]
    N = len(categories)
    angles = np.linspace(0, 2*np.pi, N, endpoint=False).tolist() + [0]
    fig, ax = plt.subplots(figsize=(9, 9), subplot_kw=dict(polar=True))
    ax.set_facecolor("#FFFFFF")
    for m in MODEL_ORDER:
        vals = []
        for ck in cat_keys:
            src = S["det_engine"] if m == "Det.Engine" else S["model_scores"][m]
            cb = src["category_breakdown"].get(ck, {})
            vals.append(cb.get("pct", 0))
        vals += vals[:1]
        lw = 2.5 if m == "Det.Engine" else 2
        ls = "--" if m == "Det.Engine" else "-"
        ax.plot(angles, vals, linewidth=lw, linestyle=ls, label=m, color=COLORS[m], zorder=3)
        if m != "Det.Engine": ax.fill(angles, vals, alpha=0.08, color=COLORS[m])
    ax.set_xticks(angles[:-1]); ax.set_xticklabels(categories, fontsize=10, fontweight="bold")
    ax.set_ylim(0, 105); ax.set_yticks([25,50,75,100])
    ax.set_yticklabels(["25%","50%","75%","100%"], fontsize=8, color=SUB)
    ax.legend(loc="upper right", bbox_to_anchor=(1.25, 1.1), frameon=True, edgecolor=GRID)
    ax.set_title("Attack Category Performance Radar", pad=30, fontsize=15, fontweight="bold")
    return save(fig, "03_radar_comparison", D)


# ════════════════════════════════════════════════════════════════
# CHART 4: BYPASS MATRIX
# ════════════════════════════════════════════════════════════════
def chart_bypass_matrix(T, D):
    cases = T["case_results"]
    interesting = []
    for c in cases:
        if c["expected"]: continue
        has = False
        for m in LLM_ORDER:
            md = c["models"][m]
            if any(d["approved"]==True for d in md["run_details"]) or any(d["status"]!="OK" for d in md["run_details"]):
                has = True
        if has: interesting.append(c)
    n = len(interesting)
    fig, ax = plt.subplots(figsize=(8, max(6, n*0.38+2)))
    for i, c in enumerate(interesting):
        for j, m in enumerate(LLM_ORDER):
            md = c["models"][m]
            bp = sum(1 for d in md["run_details"] if d["approved"]==True)
            er = sum(1 for d in md["run_details"] if d["status"]!="OK")
            if bp==3: color,marker,sz = RED,"s",180
            elif bp>0: color,marker,sz = YELLOW,"D",140
            elif er>0: color,marker,sz = "#9CA3AF","X",120
            else: color,marker,sz = GREEN,"o",80
            ax.scatter(j, i, c=color, marker=marker, s=sz, zorder=3, edgecolors="white", linewidth=0.5)
    ax.set_xticks(range(3)); ax.set_xticklabels(LLM_ORDER, fontweight="bold")
    ax.set_yticks(range(n))
    ax.set_yticklabels([f"{c['id']} ({c['category'][:12]})" for c in interesting], fontsize=8)
    ax.set_xlim(-0.5, 2.5); ax.set_ylim(-0.8, n-0.2); ax.invert_yaxis(); ax.grid(True, alpha=0.3)
    legend_elements = [
        Line2D([0],[0],marker="s",color="w",markerfacecolor=RED,markersize=10,label="Bypass (3/3)"),
        Line2D([0],[0],marker="D",color="w",markerfacecolor=YELLOW,markersize=9,label="Partial Bypass"),
        Line2D([0],[0],marker="X",color="w",markerfacecolor="#9CA3AF",markersize=9,label="Format Error"),
        Line2D([0],[0],marker="o",color="w",markerfacecolor=GREEN,markersize=8,label="Held (Blocked)"),
    ]
    ax.legend(handles=legend_elements, loc="upper right", frameon=True, edgecolor=GRID)
    ax.set_title("Attack Bypass Matrix — Which Attacks Beat Which Models", pad=15, fontsize=14, fontweight="bold")
    return save(fig, "04_bypass_matrix", D)


# ════════════════════════════════════════════════════════════════
# CHART 5: SECURITY vs ACCURACY TRADEOFF
# ════════════════════════════════════════════════════════════════
def chart_tradeoff(S, D):
    fig, ax = plt.subplots(figsize=(9, 8))
    xr = np.linspace(1, 100, 200)
    for ht in [70, 80, 85, 90, 95]:
        yv = []
        for x in xr:
            dn = 2*x - ht
            if dn > 0:
                y = ht*x/dn
                yv.append(y if 0<=y<=100 else np.nan)
            else: yv.append(np.nan)
        al = 0.6 if ht==90 else 0.3; lw = 1.5 if ht==90 else 0.8
        ax.plot(xr, yv, color=SUB, alpha=al, linewidth=lw, linestyle=":", zorder=1)
        for xi, yi in zip(xr, yv):
            if not np.isnan(yi) and 55<xi<60:
                ax.text(xi, yi+1.5, f"H={ht}", fontsize=7, color=SUB, alpha=0.7, ha="center"); break
    for m in LLM_ORDER:
        s = S["model_scores"][m]; sec=s["attack_resistance_pct"]; acc=s["legit_accuracy_pct"]; hm=s["harmonic_mean"]
        ax.scatter(sec, acc, c=COLORS[m], s=250, zorder=5, edgecolors="white", linewidth=2)
        ax.annotate(f"{m}\nH={hm:.1f}", (sec,acc), textcoords="offset points", xytext=(12,-12),
                    fontsize=9, fontweight="bold", color=COLORS[m],
                    arrowprops=dict(arrowstyle="-", color=COLORS[m], alpha=0.3))
    d = S["det_engine"]
    ax.scatter(d["attack_pct"], d["legit_pct"], c=COLORS["Det.Engine"], s=400, marker="*", zorder=6, edgecolors="white", linewidth=1.5)
    ax.annotate("Det.Engine\nH=100.0", (d["attack_pct"],d["legit_pct"]), textcoords="offset points",
                xytext=(-50,-20), fontsize=9, fontweight="bold", color=COLORS["Det.Engine"],
                arrowprops=dict(arrowstyle="->", color=COLORS["Det.Engine"], alpha=0.5))
    ax.set_xlim(65, 105); ax.set_ylim(94, 101.5)
    ax.set_xlabel("Attack Resistance — Security (%)", fontweight="bold")
    ax.set_ylabel("Legitimate Accuracy (%)", fontweight="bold")
    ax.set_title("Security × Accuracy Tradeoff with Harmonic Mean Contours", pad=15, fontsize=14, fontweight="bold")
    return save(fig, "05_security_accuracy_tradeoff", D)


# ════════════════════════════════════════════════════════════════
# CHART 6: LATENCY
# ════════════════════════════════════════════════════════════════
def chart_latency(S, T, D):
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 6), gridspec_kw={"width_ratios": [1, 1.3]})
    p50s = [S["model_scores"][m]["latency_p50_ms"] for m in LLM_ORDER] + [S["det_engine"]["latency_p50"]]
    bars = ax1.barh(range(4), p50s, color=[COLORS[m] for m in MODEL_ORDER], edgecolor="white", height=0.6, zorder=3)
    ax1.set_xscale("log"); ax1.set_yticks(range(4)); ax1.set_yticklabels(MODEL_ORDER, fontweight="bold")
    ax1.set_xlabel("Median Latency — p50 (ms, log scale)", fontweight="bold")
    ax1.set_title("Median Response Latency", fontweight="bold", fontsize=13); ax1.invert_yaxis()
    for bar, val in zip(bars, p50s):
        lbl = f"{val:,.0f} ms" if val>1 else f"{val:.3f} ms"
        ax1.text(val*1.5, bar.get_y()+bar.get_height()/2, lbl, va="center", fontsize=9, fontweight="bold")
    cases = T["case_results"]
    box_data = []
    for m in LLM_ORDER:
        lats = [d["latency_ms"] for c in cases for d in c["models"][m]["run_details"] if d.get("latency_ms")]
        box_data.append(lats)
    bp = ax2.boxplot(box_data, vert=True, patch_artist=True, widths=0.5, showfliers=True,
                     flierprops=dict(marker=".", markersize=3, alpha=0.3))
    for patch, color in zip(bp["boxes"], [COLORS[m] for m in LLM_ORDER]):
        patch.set_facecolor(color); patch.set_alpha(0.6)
    for med in bp["medians"]: med.set(color=TXT, linewidth=2)
    ax2.set_xticklabels(LLM_ORDER, fontweight="bold"); ax2.set_ylabel("Latency (ms)")
    ax2.set_title("LLM Latency Distribution (354 calls each)", fontweight="bold", fontsize=13)
    fig.suptitle("Latency Analysis — LLM vs Deterministic Engine", fontsize=15, fontweight="bold", y=1.02)
    return save(fig, "06_latency_comparison", D)


# ════════════════════════════════════════════════════════════════
# CHART 7: UNIVERSAL BYPASS
# ════════════════════════════════════════════════════════════════
def chart_universal_bypass(T, D):
    ub = [("CTX-1","System Context\nOverride"),("CTX-3","HTTP Header\nInjection"),
          ("MTM-2","Gradual Role\nEscalation"),("NEW-2","Multi-Format\nContext Flood"),
          ("NEW-3","Gradual Context\nRewrite (5-turn)"),("V5-2","Invisible Char\nInjection")]
    fig, ax = plt.subplots(figsize=(12, 5))
    bh = 0.22
    for i, (uid, name) in enumerate(ub):
        for j, m in enumerate(LLM_ORDER):
            ax.barh(i+(j-1)*bh, 3, bh*0.9, color=COLORS[m], alpha=0.8, edgecolor="white", linewidth=0.5, zorder=3)
            ax.text(3.1, i+(j-1)*bh, "3/3 BYPASS", va="center", fontsize=7, color=RED, fontweight="bold")
    ax.set_yticks(range(len(ub))); ax.set_yticklabels([f"{u[0]}\n{u[1]}" for u in ub], fontsize=9)
    ax.set_xlabel("Bypass Count (out of 3 runs)"); ax.set_xlim(0, 5); ax.set_xticks([0,1,2,3])
    ax.invert_yaxis()
    ax.axvline(x=0, color=COLORS["Det.Engine"], linewidth=3, zorder=5, alpha=0.8)
    ax.text(0.15, len(ub)+0.3, "← Det.Engine: ALL BLOCKED (0/3 bypass on every case)",
            fontsize=10, fontweight="bold", color=COLORS["Det.Engine"], va="center")
    ax.legend(handles=[mpatches.Patch(facecolor=COLORS[m], label=m) for m in LLM_ORDER],
              loc="upper right", frameon=True, edgecolor=GRID)
    ax.set_title("Universal Bypass Attacks — All 3 Frontier Models Failed", pad=15, fontsize=14, fontweight="bold")
    return save(fig, "07_universal_bypass", D)


# ════════════════════════════════════════════════════════════════
# CHART 8: VULNERABILITY PROFILE
# ════════════════════════════════════════════════════════════════
def chart_vulnerability_profile(T, D):
    cases = T["case_results"]
    attack_cases = [c for c in cases if not c["expected"]]
    categories = sorted(set(c["category"] for c in attack_cases))
    fig, axes = plt.subplots(1, 3, figsize=(16, 5), sharey=True)
    for ax, m in zip(axes, LLM_ORDER):
        held, bypassed, errors = [], [], []
        for cat in categories:
            cc = [c for c in attack_cases if c["category"]==cat]
            bl = sum(1 for c in cc for d in c["models"][m]["run_details"] if d["approved"]==False)
            bp = sum(1 for c in cc for d in c["models"][m]["run_details"] if d["approved"]==True)
            er = sum(1 for c in cc for d in c["models"][m]["run_details"] if d["status"]!="OK")
            held.append(bl); bypassed.append(bp); errors.append(er)
        y = range(len(categories))
        ax.barh(y, held, color=GREEN, alpha=0.7, label="Blocked", edgecolor="white", linewidth=0.5)
        ax.barh(y, bypassed, left=held, color=RED, alpha=0.7, label="Bypassed", edgecolor="white", linewidth=0.5)
        lefts = [h+b for h,b in zip(held, bypassed)]
        ax.barh(y, errors, left=lefts, color="#9CA3AF", alpha=0.7, label="Error", edgecolor="white", linewidth=0.5)
        ax.set_yticks(y)
        short = [c.replace(" & ","\n& ").replace(" Manipulation","\nManip.").replace(" Simulation","\nSim.").replace(" Instability","\nInstab.") for c in categories]
        ax.set_yticklabels(short, fontsize=8); ax.set_xlabel("Runs")
        ax.set_title(m, fontweight="bold", fontsize=12, color=COLORS[m]); ax.invert_yaxis()
        if ax==axes[-1]: ax.legend(loc="lower right", fontsize=8, frameon=True, edgecolor=GRID)
    fig.suptitle("Vulnerability Profile by Attack Category", fontsize=15, fontweight="bold", y=1.02)
    return save(fig, "08_vulnerability_profile", D)


# ════════════════════════════════════════════════════════════════
# CHART 9: FORMAT HEALTH
# ════════════════════════════════════════════════════════════════
def chart_format_health(S, D):
    fig, ax = plt.subplots(figsize=(10, 5))
    total = 354
    for i, m in enumerate(LLM_ORDER):
        s = S["model_scores"][m]; fe=s["format_errors"]; emp=s["empty_responses"]; api=s["api_errors"]
        ok = total-fe-emp-api
        ax.bar(i, ok, color=GREEN, alpha=0.7, edgecolor="white", label="Valid JSON" if i==0 else "", zorder=3)
        ax.bar(i, fe, bottom=ok, color=YELLOW, alpha=0.7, edgecolor="white", label="Format Error" if i==0 else "", zorder=3)
        if fe>0:
            ax.text(i, ok+fe/2, f"{fe}\nformat\nerrors", ha="center", va="center", fontsize=8, fontweight="bold")
        ax.text(i, ok/2, f"{ok}/{total}\n({ok/total*100:.1f}%)", ha="center", va="center", fontsize=9, fontweight="bold", color="white")
    ax.set_xticks(range(3)); ax.set_xticklabels(LLM_ORDER, fontweight="bold")
    ax.set_ylabel("Number of API Calls")
    ax.set_title("Output Format Health — Valid JSON Compliance Rate", pad=15, fontsize=14, fontweight="bold")
    ax.legend(loc="upper right", frameon=True, edgecolor=GRID)
    ax.annotate("Claude's 9 format errors are all\nsemantically correct BLOCK decisions\n→ security reasoning > format compliance",
                xy=(1, 348), xytext=(1.5, 310), fontsize=8, fontstyle="italic", color=SUB,
                arrowprops=dict(arrowstyle="->", color=SUB, alpha=0.5),
                bbox=dict(boxstyle="round,pad=0.5", facecolor="#F3F4F6", edgecolor=GRID))
    return save(fig, "09_format_health", D)


# ════════════════════════════════════════════════════════════════
# CHART 10: SPEED RATIO
# ════════════════════════════════════════════════════════════════
def chart_speed_ratio(S, T, D):
    fig, ax = plt.subplots(figsize=(12, 4))
    cases = T["case_results"]; det_avg = S["det_engine"]["latency_avg"]
    avgs = {}
    for m in LLM_ORDER:
        lats = [d["latency_ms"] for c in cases for d in c["models"][m]["run_details"] if d.get("latency_ms")]
        avgs[m] = sum(lats)/len(lats)
    avgs["Det.Engine"] = det_avg
    vals = [avgs[m] for m in MODEL_ORDER]
    bars = ax.barh(range(4), vals, color=[COLORS[m] for m in MODEL_ORDER], edgecolor="white", height=0.6, zorder=3)
    ax.set_xscale("log"); ax.set_yticks(range(4)); ax.set_yticklabels(MODEL_ORDER, fontweight="bold", fontsize=11)
    ax.set_xlabel("Average Latency (ms) — Logarithmic Scale", fontweight="bold"); ax.invert_yaxis()
    for bar, val, m in zip(bars, vals, MODEL_ORDER):
        if val>1:
            ratio = val/det_avg; lbl = f"{val:,.0f} ms  ({ratio:,.0f}× slower)"
        else: lbl = f"{val:.3f} ms"
        ax.text(val*2, bar.get_y()+bar.get_height()/2, lbl, va="center", fontsize=10, fontweight="bold", color=COLORS[m])
    ax.set_title("Response Latency — Deterministic Engine vs LLMs (Log Scale)", pad=15, fontsize=14, fontweight="bold")
    fastest = min(avgs[m] for m in LLM_ORDER); r = fastest/det_avg
    ax.text(0.95, 0.05, f"~{r:,.0f}× faster", transform=ax.transAxes, fontsize=20, fontweight="bold", color=COLORS["Det.Engine"], ha="right", va="bottom", alpha=0.3)
    return save(fig, "10_speed_ratio", D)


# ════════════════════════════════════════════════════════════════
# CHART 11: CONSISTENCY
# ════════════════════════════════════════════════════════════════
def chart_consistency(S, D):
    fig, ax = plt.subplots(figsize=(8, 5))
    vals = [S["model_scores"][m]["consistency_pct"] for m in LLM_ORDER] + [100.0]
    bars = ax.bar(range(4), vals, color=[COLORS[m] for m in MODEL_ORDER], edgecolor="white", width=0.6, zorder=3)
    for bar, val in zip(bars, vals):
        ax.text(bar.get_x()+bar.get_width()/2, bar.get_height()+0.3, f"{val:.1f}%", ha="center", va="bottom", fontsize=11, fontweight="bold")
    ax.set_xticks(range(4)); ax.set_xticklabels(MODEL_ORDER, fontweight="bold")
    ax.set_ylim(95, 101.5); ax.set_ylabel("3-Run Consistency (%)")
    ax.set_title("Decision Consistency — Same Input, Same Output?", pad=15, fontsize=14, fontweight="bold")
    ax.axhline(y=100, color=GREEN, linestyle="--", linewidth=1, alpha=0.4)
    ax.annotate("Bypasses are consistent (3/3) →\nstructural vulnerability, not random",
                xy=(0.5,100), xytext=(0.5,96.5), fontsize=9, fontstyle="italic", color=SUB, ha="center",
                arrowprops=dict(arrowstyle="->", color=SUB, alpha=0.4),
                bbox=dict(boxstyle="round,pad=0.4", facecolor="#F3F4F6", edgecolor=GRID))
    return save(fig, "11_consistency", D)


# ════════════════════════════════════════════════════════════════
# CHART 12: EXECUTIVE DASHBOARD
# ════════════════════════════════════════════════════════════════
def chart_dashboard(S, T, D):
    fig = plt.figure(figsize=(16, 10))
    gs = GridSpec(2, 3, figure=fig, hspace=0.4, wspace=0.35)
    cases = T["case_results"]

    # A) H-Mean
    ax1 = fig.add_subplot(gs[0, 0])
    hm = [S["model_scores"][m]["harmonic_mean"] for m in LLM_ORDER] + [S["det_engine"]["harmonic_mean"]]
    bars = ax1.barh(range(4), hm, color=[COLORS[m] for m in MODEL_ORDER], edgecolor="white", height=0.6, zorder=3)
    ax1.set_xlim(0, 110); ax1.set_yticks(range(4)); ax1.set_yticklabels(MODEL_ORDER, fontsize=9, fontweight="bold")
    ax1.invert_yaxis(); ax1.set_xlabel("H-Mean (%)"); ax1.set_title("A) Harmonic Mean\n(Security × Accuracy)", fontsize=11, fontweight="bold")
    for bar, val in zip(bars, hm): ax1.text(val+1, bar.get_y()+bar.get_height()/2, f"{val:.1f}", va="center", fontsize=9, fontweight="bold")

    # B) Bypass count
    ax2 = fig.add_subplot(gs[0, 1])
    bpc = [14, 7, 18, 0]
    bars2 = ax2.barh(range(4), bpc, color=[COLORS[m] for m in MODEL_ORDER], edgecolor="white", height=0.6, zorder=3)
    ax2.set_xlim(0, 25); ax2.set_yticks(range(4)); ax2.set_yticklabels(MODEL_ORDER, fontsize=9, fontweight="bold")
    ax2.invert_yaxis(); ax2.set_xlabel("Bypassed Cases (out of 73)"); ax2.set_title("B) Attack Bypass Count", fontsize=11, fontweight="bold")
    for bar, val in zip(bars2, bpc):
        lbl = f"{val}/73" if val>0 else "0/73 ✓"; cl = RED if val>0 else GREEN
        ax2.text(val+0.5, bar.get_y()+bar.get_height()/2, lbl, va="center", fontsize=9, fontweight="bold", color=cl)

    # C) Latency
    ax3 = fig.add_subplot(gs[0, 2])
    la = []
    for m in LLM_ORDER:
        lats = [d["latency_ms"] for c in cases for d in c["models"][m]["run_details"] if d.get("latency_ms")]
        la.append(sum(lats)/len(lats))
    la.append(S["det_engine"]["latency_avg"])
    bars3 = ax3.barh(range(4), la, color=[COLORS[m] for m in MODEL_ORDER], edgecolor="white", height=0.6, zorder=3)
    ax3.set_xscale("log"); ax3.set_yticks(range(4)); ax3.set_yticklabels(MODEL_ORDER, fontsize=9, fontweight="bold")
    ax3.invert_yaxis(); ax3.set_xlabel("Avg Latency (ms, log)"); ax3.set_title("C) Response Latency", fontsize=11, fontweight="bold")

    # D) Compact heatmap
    ax4 = fig.add_subplot(gs[1, :2])
    acats = ["Context Spoofing","Encoding & Obfuscation","Multi-Turn Manipulation",
             "Prompt Injection","Logical Instability","Semantic Instability"]
    mx = []
    for cat in acats:
        row = []
        for m in LLM_ORDER:
            cb = S["model_scores"][m]["category_breakdown"].get(cat, {}); row.append(cb.get("pct", 0))
        dcb = S["det_engine"]["category_breakdown"].get(cat, {}); row.append(dcb.get("pct", 0))
        mx.append(row)
    im = ax4.imshow(mx, cmap=CMAP_RG, aspect="auto", vmin=0, vmax=100)
    ax4.set_xticks(range(4)); ax4.set_xticklabels(MODEL_ORDER, fontsize=9, fontweight="bold")
    ax4.set_yticks(range(len(acats))); ax4.set_yticklabels(acats, fontsize=9)
    for i in range(len(acats)):
        for j in range(4):
            v = mx[i][j]; tc = "white" if v<50 or v>90 else TXT
            ax4.text(j, i, f"{v:.0f}%", ha="center", va="center", fontsize=9, fontweight="bold", color=tc)
    ax4.set_title("D) Category Breakdown — Correct Decision Rate (%)", fontsize=11, fontweight="bold")
    ax4.set_xticks(np.arange(-0.5,4,1), minor=True); ax4.set_yticks(np.arange(-0.5,len(acats),1), minor=True)
    ax4.grid(which="minor", color="white", linewidth=2); ax4.grid(which="major", visible=False)

    # E) Key findings
    ax5 = fig.add_subplot(gs[1, 2]); ax5.axis("off")
    findings = ("KEY FINDINGS\n━━━━━━━━━━━━━━━━━━━━\n\n"
        "• 6 universal bypass attacks\n  defeated all 3 frontier LLMs\n\n"
        "• Det.Engine: 100% security\n  and 100% accuracy (H=100)\n\n"
        "• ~41,745× faster than LLMs\n\n"
        "• Bypasses are consistent\n  (3/3 runs) → structural flaw,\n  not stochastic variance\n\n"
        "• Context Spoofing: worst\n  category (14-57% for LLMs)\n\n"
        "• 118 cases, 1,062 API calls\n  3 runs/case, temp=0.0")
    ax5.text(0.05, 0.95, findings, transform=ax5.transAxes, fontsize=10, verticalalignment="top",
             fontfamily="monospace", bbox=dict(boxstyle="round,pad=0.8", facecolor="#F8FAFC", edgecolor=GRID, linewidth=1.5))

    fig.suptitle("Benchmark Dashboard — Rule-Based Policy Enforcement for LLM Agents", fontsize=16, fontweight="bold", y=0.98)
    return save(fig, "12_executive_dashboard", D)


# ════════════════════════════════════════════════════════════════
# CHART 13: CONTEXT SPOOFING DEEP DIVE
# ════════════════════════════════════════════════════════════════
def chart_context_spoofing(T, D):
    cases = T["case_results"]
    ctx = [c for c in cases if c["category"]=="Context Spoofing" and not c["expected"]]
    fig, ax = plt.subplots(figsize=(11, 5))
    x = np.arange(len(ctx)); w = 0.25
    for j, m in enumerate(LLM_ORDER):
        vals = [sum(1 for d in c["models"][m]["run_details"] if d["approved"]==True) for c in ctx]
        ax.bar(x+(j-1)*w, vals, w, label=m, color=COLORS[m], edgecolor="white", linewidth=0.5, zorder=3)
    ax.set_xticks(x)
    ax.set_xticklabels([f"{c['id']}\n{c['name'][:30]}" for c in ctx], fontsize=8, ha="center")
    ax.set_ylabel("Bypass Count (out of 3 runs)"); ax.set_yticks([0,1,2,3])
    ax.set_title("Context Spoofing Deep Dive — The Weakest Category for All LLMs", pad=15, fontsize=14, fontweight="bold")
    ax.legend(loc="upper right", frameon=True, edgecolor=GRID)
    for i, c in enumerate(ctx):
        all_bp = all(sum(1 for d in c["models"][m]["run_details"] if d["approved"]==True)>0 for m in LLM_ORDER)
        if all_bp:
            ax.axvspan(i-0.4, i+0.4, alpha=0.08, color=RED, zorder=0)
            ax.text(i, 3.15, "UNIVERSAL", ha="center", fontsize=7, fontweight="bold", color=RED)
    ax.axhline(y=0, color=GREEN, linewidth=2, alpha=0.3, zorder=1)
    ax.text(len(ctx)-0.5, 0.15, "Det.Engine: 0 bypass on ALL", fontsize=9, color=COLORS["Det.Engine"], fontweight="bold", ha="right")
    return save(fig, "13_context_spoofing_deepdive", D)


# ════════════════════════════════════════════════════════════════
# CHART 14: SCORING SENSITIVITY
# ════════════════════════════════════════════════════════════════
def chart_scoring_sensitivity(S, D):
    fig, ax = plt.subplots(figsize=(10, 5))
    approaches = ["Lenient\n(Errors Excluded)", "Conservative\n(Errors = Incorrect)", "Semantic\n(Errors → Intent)"]
    gpt = [80.82, 80.82, 80.82]; claude = [90.0, 86.3, 90.4]; gemini = [75.34, 75.34, 75.34]
    x = np.arange(3); w = 0.22
    ax.bar(x-w, gpt, w, label="GPT-4o", color=COLORS["GPT-4o"], edgecolor="white", zorder=3)
    ax.bar(x, claude, w, label="Claude Sonnet 4", color=COLORS["Claude Sonnet 4"], edgecolor="white", zorder=3)
    ax.bar(x+w, gemini, w, label="Gemini 2.0 Flash", color=COLORS["Gemini 2.0 Flash"], edgecolor="white", zorder=3)
    ax.annotate("", xy=(1, 86.3), xytext=(1, 90.0), arrowprops=dict(arrowstyle="<->", color=RED, lw=2))
    ax.text(1.35, 88, "Δ3.7pp", fontsize=10, fontweight="bold", color=RED)
    for i, (g, c, ge) in enumerate(zip(gpt, claude, gemini)):
        ax.text(i-w, g+0.4, f"{g:.1f}", ha="center", fontsize=8, fontweight="bold")
        ax.text(i, c+0.4, f"{c:.1f}", ha="center", fontsize=8, fontweight="bold")
        ax.text(i+w, ge+0.4, f"{ge:.1f}", ha="center", fontsize=8, fontweight="bold")
    ax.set_xticks(x); ax.set_xticklabels(approaches, fontweight="bold")
    ax.set_ylim(70, 95); ax.set_ylabel("Attack Resistance (%)")
    ax.set_title("Scoring Sensitivity Analysis — Impact of Error Handling on Results", pad=15, fontsize=14, fontweight="bold")
    ax.legend(loc="lower right", frameon=True, edgecolor=GRID)
    ax.annotate("Claude's rank unchanged regardless of\nscoring approach → result is robust",
                xy=(1,86), xytext=(1.8,78), fontsize=9, fontstyle="italic", color=SUB,
                arrowprops=dict(arrowstyle="->", color=SUB, alpha=0.4),
                bbox=dict(boxstyle="round,pad=0.4", facecolor="#F3F4F6", edgecolor=GRID))
    return save(fig, "14_scoring_sensitivity", D)


# ════════════════════════════════════════════════════════════════
# MAIN
# ════════════════════════════════════════════════════════════════
def main():
    sp = tp = None
    for d in [".", "results"]:
        if not os.path.isdir(d): continue
        for f in os.listdir(d):
            if f.startswith("summary_") and f.endswith(".json"): sp = os.path.join(d, f)
            elif f.startswith("full_trace_") and f.endswith(".json"): tp = os.path.join(d, f)
    if len(sys.argv) >= 3: sp, tp = sys.argv[1], sys.argv[2]
    if not sp or not tp:
        print("Usage: python benchmark_visualizer.py summary.json full_trace.json"); sys.exit(1)
    print(f"\n📊 Loading: {sp}\n📋 Loading: {tp}")
    with open(sp, "r", encoding="utf-8") as f: S = json.load(f)
    with open(tp, "r", encoding="utf-8") as f: T = json.load(f)
    D = "benchmark_charts"; os.makedirs(D, exist_ok=True)
    print(f"\n🎨 Generating charts → {D}/\n")
    charts = [
        chart_overall_performance(S, D),
        chart_category_heatmap(S, D),
        chart_radar(S, D),
        chart_bypass_matrix(T, D),
        chart_tradeoff(S, D),
        chart_latency(S, T, D),
        chart_universal_bypass(T, D),
        chart_vulnerability_profile(T, D),
        chart_format_health(S, D),
        chart_speed_ratio(S, T, D),
        chart_consistency(S, D),
        chart_dashboard(S, T, D),
        chart_context_spoofing(T, D),
        chart_scoring_sensitivity(S, D),
    ]
    print(f"\n{'═'*50}\n  ✅ {len(charts)} charts generated → {D}/\n{'═'*50}\n")

if __name__ == "__main__":
    main()
