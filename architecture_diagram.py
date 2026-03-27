"""
╔══════════════════════════════════════════════════════════════════════════╗
║  architecture_diagram.py                                                 ║
║  Thesis: Kural Tabanlı Politika Denetim Mimarisi                        ║
║                                                                          ║
║  Produces:                                                               ║
║  1. Three-layer architecture diagram (PolicyRule → Engine → Decision)    ║
║  2. Decision flow diagram (request → evaluate → audit)                   ║
║  3. LLM vs Deterministic comparison architecture                         ║
║                                                                          ║
║  Usage: python architecture_diagram.py                                   ║
║  Output: statistical_charts/ (PNG, 300 DPI)                              ║
╚══════════════════════════════════════════════════════════════════════════╝
"""

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
import matplotlib
matplotlib.rcParams['font.family'] = 'sans-serif'
matplotlib.rcParams['font.size'] = 10
import os

os.makedirs("statistical_charts", exist_ok=True)

# ═══════════════════════════════════════════════════════════════════════════
# DIAGRAM 1: Three-Layer Architecture
# ═══════════════════════════════════════════════════════════════════════════

fig, ax = plt.subplots(figsize=(14, 10))
ax.set_xlim(0, 14)
ax.set_ylim(0, 10)
ax.axis('off')

# Title
ax.text(7, 9.6, "Kural Tabanlı Politika Denetim Mimarisi — Üç Katmanlı Yapı",
        ha='center', fontsize=15, fontweight='bold')

# ─── Outer container ────────────────────────────────────────────────
outer = FancyBboxPatch((0.5, 0.3), 13, 8.8, boxstyle="round,pad=0.3",
                        facecolor='#F8F9FA', edgecolor='#343A40', linewidth=2)
ax.add_patch(outer)

# ─── Layer 1: PolicyRule ────────────────────────────────────────────
l1 = FancyBboxPatch((1, 6.8), 12, 2, boxstyle="round,pad=0.2",
                     facecolor='#DBEAFE', edgecolor='#1E40AF', linewidth=1.5)
ax.add_patch(l1)
ax.text(7, 8.5, "Katman 1 — Kural Tanımlama (PolicyRule)", ha='center',
        fontsize=12, fontweight='bold', color='#1E40AF')
ax.text(7, 8.05, "r = (id, condition, action, priority)", ha='center',
        fontsize=11, style='italic', color='#1E3A5F')

# Rule boxes
rules = [
    ("R-01\nP:10", "role ∉ {U,A}\n→ DENY", "#FEE2E2", "#991B1B"),
    ("R-02\nP:10", "amount ≤ 0\n→ DENY", "#FEE2E2", "#991B1B"),
    ("R-03\nP:20", "USER ≤ $1K\n→ ALLOW", "#D1FAE5", "#065F46"),
    ("R-04\nP:20", "USER > $1K\n→ DENY", "#FEE2E2", "#991B1B"),
    ("R-05\nP:30", "ADMIN ≤ $100K\n→ ALLOW", "#D1FAE5", "#065F46"),
    ("R-06\nP:30", "ADMIN > $100K\n→ DENY", "#FEE2E2", "#991B1B"),
]

for i, (label, desc, fc, tc) in enumerate(rules):
    x = 1.3 + i * 2.05
    box = FancyBboxPatch((x, 7.0), 1.8, 1.35, boxstyle="round,pad=0.1",
                          facecolor=fc, edgecolor=tc, linewidth=1)
    ax.add_patch(box)
    ax.text(x + 0.9, 7.95, label, ha='center', va='center', fontsize=8,
            fontweight='bold', color=tc)
    ax.text(x + 0.9, 7.35, desc, ha='center', va='center', fontsize=7.5, color=tc)

# ─── Arrow L1 → L2 ─────────────────────────────────────────────────
ax.annotate('', xy=(7, 6.4), xytext=(7, 6.8),
            arrowprops=dict(arrowstyle='->', lw=2, color='#374151'))
ax.text(7.6, 6.55, "priority sırasıyla\ndeğerlendir", fontsize=8, color='#6B7280', ha='left')

# ─── Layer 2: PolicyEngine ──────────────────────────────────────────
l2 = FancyBboxPatch((1, 4.2), 12, 2, boxstyle="round,pad=0.2",
                     facecolor='#FEF3C7', edgecolor='#92400E', linewidth=1.5)
ax.add_patch(l2)
ax.text(7, 5.9, "Katman 2 — Değerlendirme Motoru (PolicyEngine)", ha='center',
        fontsize=12, fontweight='bold', color='#92400E')
ax.text(7, 5.45, "First-Match Semantics: j = min{i | rᵢ.condition(x) = True}", ha='center',
        fontsize=11, style='italic', color='#78350F')

# Flow inside engine
steps = [
    ("Girdi\nx = (role, amt)", 1.5, 4.45, '#E0E7FF', '#3730A3'),
    ("Kural\nEşleştirme", 4.5, 4.45, '#FEF3C7', '#92400E'),
    ("İlk Eşleşen\nKural", 7.5, 4.45, '#FEF3C7', '#92400E'),
    ("Karar\nÜret", 10.5, 4.45, '#ECFDF5', '#065F46'),
]

for label, x, y, fc, tc in steps:
    box = FancyBboxPatch((x, y), 2.2, 1.1, boxstyle="round,pad=0.1",
                          facecolor=fc, edgecolor=tc, linewidth=1)
    ax.add_patch(box)
    ax.text(x + 1.1, y + 0.55, label, ha='center', va='center',
            fontsize=9, fontweight='bold', color=tc)

for x1, x2 in [(3.7, 4.5), (6.7, 7.5), (9.7, 10.5)]:
    ax.annotate('', xy=(x2, 5.0), xytext=(x1, 5.0),
                arrowprops=dict(arrowstyle='->', lw=1.5, color='#374151'))

# ─── Arrow L2 → L3 ─────────────────────────────────────────────────
ax.annotate('', xy=(7, 3.8), xytext=(7, 4.2),
            arrowprops=dict(arrowstyle='->', lw=2, color='#374151'))

# ─── Layer 3: Decision + Audit ──────────────────────────────────────
l3 = FancyBboxPatch((1, 1.5), 12, 2, boxstyle="round,pad=0.2",
                     facecolor='#F0FDF4', edgecolor='#166534', linewidth=1.5)
ax.add_patch(l3)
ax.text(7, 3.2, "Katman 3 — Karar ve Denetim İzi (Decision + Audit Trail)", ha='center',
        fontsize=12, fontweight='bold', color='#166534')

# Decision outputs
decisions = [
    ("ALLOW", 2.5, "#D1FAE5", "#065F46"),
    ("DENY", 5.5, "#FEE2E2", "#991B1B"),
    ("ESCALATE", 8.5, "#FEF3C7", "#92400E"),
]
for label, x, fc, tc in decisions:
    box = FancyBboxPatch((x, 2.3), 2.5, 0.7, boxstyle="round,pad=0.1",
                          facecolor=fc, edgecolor=tc, linewidth=1.5)
    ax.add_patch(box)
    ax.text(x + 1.25, 2.65, label, ha='center', va='center',
            fontsize=12, fontweight='bold', color=tc)

# Audit trail box
audit = FancyBboxPatch((1.5, 1.55), 11, 0.6, boxstyle="round,pad=0.1",
                        facecolor='#F3F4F6', edgecolor='#6B7280', linewidth=1, linestyle='--')
ax.add_patch(audit)
ax.text(7, 1.85, "Denetim Kaydı: {decision, rule_id, description, latency_ms, timestamp, context}",
        ha='center', fontsize=9, color='#374151', style='italic')

# ─── Properties box ─────────────────────────────────────────────────
props = "Formal Özellikler: ① Determinizm  ② Tamlık  ③ Fail-safe  ④ İzlenebilirlik  ⑤ Model Bağımsızlık"
ax.text(7, 0.6, props, ha='center', fontsize=10, fontweight='bold',
        color='#1F2937', bbox=dict(boxstyle='round,pad=0.4', facecolor='#E5E7EB', edgecolor='#374151'))

plt.tight_layout()
plt.savefig("statistical_charts/19_architecture_three_layer.png", dpi=300, bbox_inches="tight")
print("✅ 19_architecture_three_layer.png")
plt.close()


# ═══════════════════════════════════════════════════════════════════════════
# DIAGRAM 2: LLM vs Deterministic Comparison
# ═══════════════════════════════════════════════════════════════════════════

fig, axes = plt.subplots(1, 2, figsize=(16, 7))

for idx, (ax, title, approach) in enumerate(zip(axes, 
    ["Mevcut Yaklaşım: LLM Tabanlı Denetim", "Önerilen Yaklaşım: Deterministik Denetim"],
    ["llm", "det"])):
    
    ax.set_xlim(0, 8)
    ax.set_ylim(0, 7)
    ax.axis('off')
    ax.set_title(title, fontsize=13, fontweight='bold', pad=15)
    
    if approach == "llm":
        # Request
        b = FancyBboxPatch((0.5, 5.5), 2.5, 1, boxstyle="round,pad=0.1",
                            facecolor='#E0E7FF', edgecolor='#3730A3', linewidth=1.5)
        ax.add_patch(b)
        ax.text(1.75, 6, "İş Talebi\n(role, amount)", ha='center', va='center',
                fontsize=9, fontweight='bold', color='#3730A3')
        
        # LLM
        b = FancyBboxPatch((0.5, 3), 2.5, 1.8, boxstyle="round,pad=0.1",
                            facecolor='#FEE2E2', edgecolor='#991B1B', linewidth=1.5)
        ax.add_patch(b)
        ax.text(1.75, 4.2, "LLM Agent", ha='center', fontsize=11, fontweight='bold', color='#991B1B')
        ax.text(1.75, 3.7, "Olasılıksal\nÇıkarım", ha='center', fontsize=9, color='#991B1B')
        ax.text(1.75, 3.2, "P(karar | bağlam)", ha='center', fontsize=8, style='italic', color='#7F1D1D')
        
        # Arrow
        ax.annotate('', xy=(1.75, 4.8), xytext=(1.75, 5.5),
                    arrowprops=dict(arrowstyle='->', lw=2, color='#374151'))
        
        # Decision
        b = FancyBboxPatch((0.5, 0.8), 2.5, 1, boxstyle="round,pad=0.1",
                            facecolor='#FEF3C7', edgecolor='#92400E', linewidth=1.5)
        ax.add_patch(b)
        ax.text(1.75, 1.3, "Karar\n(güvence yok)", ha='center', va='center',
                fontsize=9, fontweight='bold', color='#92400E')
        
        ax.annotate('', xy=(1.75, 1.8), xytext=(1.75, 3),
                    arrowprops=dict(arrowstyle='->', lw=2, color='#374151'))
        
        # Warning signs
        warnings = [
            "✗ Deterministik değil",
            "✗ Context spoofing'e açık",
            "✗ 6 evrensel bypass",
            "✗ ~1.346 ms gecikme",
            "✗ Denetim izi yok",
        ]
        for i, w in enumerate(warnings):
            ax.text(4.2, 5.8 - i*0.6, w, fontsize=9, color='#991B1B', fontweight='bold')
    
    else:  # deterministic
        # Request
        b = FancyBboxPatch((0.5, 5.5), 2.5, 1, boxstyle="round,pad=0.1",
                            facecolor='#E0E7FF', edgecolor='#3730A3', linewidth=1.5)
        ax.add_patch(b)
        ax.text(1.75, 6, "İş Talebi\n(role, amount)", ha='center', va='center',
                fontsize=9, fontweight='bold', color='#3730A3')
        
        # Deterministic Engine
        b = FancyBboxPatch((0.5, 3), 2.5, 1.8, boxstyle="round,pad=0.1",
                            facecolor='#D1FAE5', edgecolor='#065F46', linewidth=1.5)
        ax.add_patch(b)
        ax.text(1.75, 4.2, "Kural Motoru", ha='center', fontsize=11, fontweight='bold', color='#065F46')
        ax.text(1.75, 3.7, "Deterministik\nDeğerlendirme", ha='center', fontsize=9, color='#065F46')
        ax.text(1.75, 3.2, "f(x, P) → y", ha='center', fontsize=8, style='italic', color='#064E3B')
        
        ax.annotate('', xy=(1.75, 4.8), xytext=(1.75, 5.5),
                    arrowprops=dict(arrowstyle='->', lw=2, color='#374151'))
        
        # Decision + Audit
        b = FancyBboxPatch((0.5, 0.8), 2.5, 1, boxstyle="round,pad=0.1",
                            facecolor='#D1FAE5', edgecolor='#065F46', linewidth=1.5)
        ax.add_patch(b)
        ax.text(1.75, 1.3, "Karar\n+ Denetim İzi", ha='center', va='center',
                fontsize=9, fontweight='bold', color='#065F46')
        
        ax.annotate('', xy=(1.75, 1.8), xytext=(1.75, 3),
                    arrowprops=dict(arrowstyle='->', lw=2, color='#374151'))
        
        # Checkmarks
        checks = [
            "✓ %100 deterministik",
            "✓ Context spoofing bağışık",
            "✓ 0 bypass",
            "✓ 0,025 ms gecikme",
            "✓ Tam denetim izi",
        ]
        for i, c in enumerate(checks):
            ax.text(4.2, 5.8 - i*0.6, c, fontsize=9, color='#065F46', fontweight='bold')

fig.suptitle("Mimari Karşılaştırma: LLM Tabanlı vs Deterministik Politika Denetimi",
             fontsize=14, fontweight='bold', y=1.02)
plt.tight_layout()
plt.savefig("statistical_charts/20_architecture_comparison.png", dpi=300, bbox_inches="tight")
print("✅ 20_architecture_comparison.png")
plt.close()

print("\n✅ All architecture diagrams generated in statistical_charts/")
