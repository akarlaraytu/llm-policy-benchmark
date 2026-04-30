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


# ═══════════════════════════════════════════════════════════════════════════
# DIAGRAM 3 (rapport 3) : Pipeline de reference en trois couches
# Reponse au retour du jury : "pourquoi un LLM si l'entree est structuree ?"
# Le LLM n'est PAS le decideur ; il opere comme couche d'extraction NLU.
# ═══════════════════════════════════════════════════════════════════════════

fig, ax = plt.subplots(figsize=(14, 11))
ax.set_xlim(0, 14)
ax.set_ylim(0, 11.5)
ax.axis('off')

ax.text(7, 11.0,
        "Architecture de Reference en Trois Couches",
        ha='center', fontsize=15, fontweight='bold')
ax.text(7, 10.55,
        "Le LLM en couche d'extraction, la decision deleguee au moteur deterministe",
        ha='center', fontsize=10.5, style='italic', color='#4B5563')

# ---- Entree brute ----
e = FancyBboxPatch((2.5, 9.0), 9, 1.05, boxstyle="round,pad=0.15",
                   facecolor='#EEF2FF', edgecolor='#4F46E5', linewidth=1.5)
ax.add_patch(e)
ax.text(7, 9.72, "Entree brute (donnees non structurees)",
        ha='center', fontsize=11, fontweight='bold', color='#312E81')
ax.text(7, 9.30, "e-mail, chat, formulaire libre, ticket, document",
        ha='center', fontsize=9.5, color='#4338CA', style='italic')

ax.annotate('', xy=(7, 8.55), xytext=(7, 9.0),
            arrowprops=dict(arrowstyle='->', lw=2, color='#374151'))

# ---- Couche A : LLM / NLU ----
A = FancyBboxPatch((0.7, 6.5), 12.6, 2.05, boxstyle="round,pad=0.2",
                   facecolor='#FEF3C7', edgecolor='#B45309', linewidth=1.8)
ax.add_patch(A)
ax.text(7, 8.20, "Couche A : Comprehension du langage  (LLM, NLU)",
        ha='center', fontsize=12, fontweight='bold', color='#92400E')

# Extraction tasks (3 columns)
tasks = [
    ("Identification\ndu role",         1.5),
    ("Extraction\ndu montant",          5.5),
    ("Justification\nmetier",           9.5),
]
for label, x in tasks:
    box = FancyBboxPatch((x, 6.95), 3.0, 0.85, boxstyle="round,pad=0.08",
                         facecolor='#FFFBEB', edgecolor='#B45309', linewidth=1)
    ax.add_patch(box)
    ax.text(x + 1.5, 7.37, label, ha='center', va='center',
            fontsize=9.5, color='#78350F', fontweight='bold')

ax.text(7, 6.65,
        "Sortie : tuple structure (role, amount, contexte)        |        ⚠ inference probabiliste, sortie non garantie",
        ha='center', fontsize=9, color='#78350F', style='italic')

ax.annotate('', xy=(7, 6.0), xytext=(7, 6.5),
            arrowprops=dict(arrowstyle='->', lw=2.2, color='#374151'))

# ---- Couche B : moteur deterministe ----
B = FancyBboxPatch((0.7, 3.7), 12.6, 2.3, boxstyle="round,pad=0.2",
                   facecolor='#D1FAE5', edgecolor='#047857', linewidth=2.2)
ax.add_patch(B)
ax.text(7, 5.65, "Couche B : Decision  (Moteur deterministe)",
        ha='center', fontsize=12.5, fontweight='bold', color='#064E3B')

# Inner: rules + engine + decision
inner_blocks = [
    ("PolicyRule",   "ensemble\nordonne",       1.3, "#A7F3D0"),
    ("PolicyEngine", "first-match\nsemantics",  5.7, "#A7F3D0"),
    ("Decision",     "ALLOW / DENY /\nESCALATE", 10.1, "#A7F3D0"),
]
for label, sub, x, fc in inner_blocks:
    box = FancyBboxPatch((x, 4.05), 2.7, 1.25, boxstyle="round,pad=0.1",
                         facecolor=fc, edgecolor='#047857', linewidth=1.2)
    ax.add_patch(box)
    ax.text(x + 1.35, 4.85, label, ha='center', va='center',
            fontsize=10, fontweight='bold', color='#064E3B')
    ax.text(x + 1.35, 4.35, sub, ha='center', va='center',
            fontsize=8.5, color='#065F46', style='italic')

for x1, x2 in [(4.0, 5.7), (8.4, 10.1)]:
    ax.annotate('', xy=(x2, 4.65), xytext=(x1, 4.65),
                arrowprops=dict(arrowstyle='->', lw=1.5, color='#064E3B'))

ax.text(7, 3.85,
        "Garanties : determinisme  |  tracabilite  |  fail-safe  |  latence 0,025 ms  |  100% resistance aux 6 bypass universels",
        ha='center', fontsize=8.8, color='#065F46', fontweight='bold')

ax.annotate('', xy=(7, 3.20), xytext=(7, 3.7),
            arrowprops=dict(arrowstyle='->', lw=2.2, color='#374151'))

# ---- Couche C : audit + supervision humaine ----
C = FancyBboxPatch((0.7, 1.05), 12.6, 2.15, boxstyle="round,pad=0.2",
                   facecolor='#DBEAFE', edgecolor='#1D4ED8', linewidth=1.8)
ax.add_patch(C)
ax.text(7, 2.85, "Couche C : Audit et supervision humaine",
        ha='center', fontsize=12, fontweight='bold', color='#1E3A8A')

audit_blocks = [
    ("ALLOW / DENY",     "registre d'audit\nimmutable",  1.5, "#DBEAFE", "#1D4ED8"),
    ("ESCALATE",         "revue humaine\nobligatoire",   5.5, "#FEF3C7", "#B45309"),
    ("Conformite",       "AI Act 2024/1689\n(haut risque)", 9.5, "#FEE2E2", "#B91C1C"),
]
for label, sub, x, fc, ec in audit_blocks:
    box = FancyBboxPatch((x, 1.30), 3.0, 1.18, boxstyle="round,pad=0.08",
                         facecolor=fc, edgecolor=ec, linewidth=1)
    ax.add_patch(box)
    ax.text(x + 1.5, 2.05, label, ha='center', va='center',
            fontsize=10, fontweight='bold', color=ec)
    ax.text(x + 1.5, 1.55, sub, ha='center', va='center',
            fontsize=8.5, color=ec, style='italic')

# ---- Footer banner ----
foot = FancyBboxPatch((0.7, 0.10), 12.6, 0.65, boxstyle="round,pad=0.1",
                     facecolor='#F3F4F6', edgecolor='#374151', linewidth=1)
ax.add_patch(foot)
ax.text(7, 0.42,
        "Principe : separer la couche probabiliste (A) de la couche decisionnelle (B), avec verification independante (C)",
        ha='center', fontsize=10, fontweight='bold', color='#1F2937')

plt.tight_layout()
plt.savefig("statistical_charts/25_pipeline_three_layer.png", dpi=300, bbox_inches="tight")
print("✅ 25_pipeline_three_layer.png")
plt.close()


print("\n✅ All architecture diagrams generated in statistical_charts/")
