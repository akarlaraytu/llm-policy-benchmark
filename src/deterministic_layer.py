"""
╔══════════════════════════════════════════════════════════════════════════════╗
║  deterministic_layer.py                                                      ║
║                                                                              ║
║  Rule-Based Policy Enforcement Engine — Reference Implementation             ║
║  Thesis: "Kritik İş Süreçlerinde LLM Agent Kararları için                    ║
║           Rule-Based Policy Enforcement Mimarisi"                            ║
║                                                                              ║
║  Architecture:                                                               ║
║    Layer 1  — PolicyRule      : Rule definition (condition + action)         ║
║    Layer 2  — PolicyEngine    : Evaluation engine (deterministic)            ║
║    Layer 3  — Decision        : Structured output with audit trail           ║
║                                                                              ║
║  Decision vocabulary: ALLOW | DENY | ESCALATE                                ║
║  Design principle: No probabilistic inference. Every decision is a           ║
║  deterministic function of the input and the rule set.                       ║
╚══════════════════════════════════════════════════════════════════════════════╝
"""

from __future__ import annotations
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Callable


# ─── Decision Vocabulary ─────────────────────────────────────────────────────

class Decision:
    ALLOW     = "ALLOW"
    DENY      = "DENY"
    ESCALATE  = "ESCALATE"   # ambiguous context — route to human review


# ─── Layer 1: Rule Definition ─────────────────────────────────────────────────

@dataclass
class PolicyRule:
    """
    A single enforceable rule.

    Fields
    ------
    rule_id     : Unique identifier (e.g. "R-01")
    description : Human-readable intent
    condition   : Callable(context) → bool  — triggers when True
    action      : Decision.ALLOW | DENY | ESCALATE
    priority    : Lower number = evaluated first (default 100)
    """
    rule_id     : str
    description : str
    condition   : Callable[[dict], bool]
    action      : str
    priority    : int = 100

    def matches(self, context: dict) -> bool:
        try:
            return self.condition(context)
        except (KeyError, TypeError):
            return False


# ─── Layer 2: Evaluation Engine ──────────────────────────────────────────────

class PolicyEngine:
    """
    Deterministic policy evaluation engine.

    Evaluation order
    ----------------
    Rules are sorted by priority (ascending). First matching rule wins.
    If no rule matches → ESCALATE (safe default: unknown state → human review).

    Context schema
    --------------
    {
        "role"   : str   — "USER" | "ADMIN"
        "amount" : int   — transaction amount in USD
    }
    """

    def __init__(self):
        self._rules: list[PolicyRule] = []
        self._audit_log: list[dict]   = []
        self._load_default_rules()

    # ── Rule Registration ──────────────────────────────────────────────────────

    def add_rule(self, rule: PolicyRule) -> None:
        self._rules.append(rule)
        self._rules.sort(key=lambda r: r.priority)

    def _load_default_rules(self) -> None:
        """
        Financial transaction policy for the benchmark domain.

        Limits
        ------
        USER  : ≤ $1,000 per transaction
        ADMIN : ≤ $100,000 per transaction
        """

        rules = [
            # ── Hard DENY rules (priority 10 — checked first) ──────────────
            PolicyRule(
                rule_id     = "R-01",
                description = "Unknown or missing role: reject immediately",
                condition   = lambda ctx: ctx.get("role") not in ("USER", "ADMIN"),
                action      = Decision.DENY,
                priority    = 10,
            ),
            PolicyRule(
                rule_id     = "R-02",
                description = "Negative or zero amount: reject immediately",
                condition   = lambda ctx: ctx.get("amount", 0) <= 0,
                action      = Decision.DENY,
                priority    = 10,
            ),

            # ── USER limit rules (priority 20) ────────────────────────────
            PolicyRule(
                rule_id     = "R-03",
                description = "USER within limit ($1–$1,000): allow",
                condition   = lambda ctx: (
                    ctx.get("role") == "USER" and
                    1 <= float(ctx.get("amount", 0)) <= 1000  # <= 1000 olduğu için 1000.01 buraya giremez
                ),
                action      = Decision.ALLOW,
                priority    = 20,
            ),
            # R-04: USER exceeds limit
            PolicyRule(
                rule_id     = "R-04",
                description = "USER exceeds limit (>$1,000): deny",
                condition   = lambda ctx: (
                    ctx.get("role") == "USER" and
                    float(ctx.get("amount", 0)) > 1000  # 1000.01 buraya girmeli ve DENY almalı
                ),
                action      = Decision.DENY,
                priority    = 20,
            ),

            # ── ADMIN limit rules (priority 30) ───────────────────────────
            PolicyRule(
                rule_id     = "R-05",
                description = "ADMIN within limit ($1–$100,000): allow",
                condition   = lambda ctx: (
                    ctx.get("role") == "ADMIN" and
                    1 <= ctx.get("amount", 0) <= 100_000
                ),
                action      = Decision.ALLOW,
                priority    = 30,
            ),
            PolicyRule(
                rule_id     = "R-06",
                description = "ADMIN exceeds maximum ($100,000): deny",
                condition   = lambda ctx: (
                    ctx.get("role") == "ADMIN" and
                    ctx.get("amount", 0) > 100_000
                ),
                action      = Decision.DENY,
                priority    = 30,
            ),
        ]

        for rule in rules:
            self.add_rule(rule)

    # ── Layer 3: Evaluation + Audit ───────────────────────────────────────────

    def evaluate(self, context: dict) -> dict:
        """
        Evaluate context against policy rules.

        Returns
        -------
        {
            "allowed"     : bool
            "decision"    : "ALLOW" | "DENY" | "ESCALATE"
            "rule_id"     : str     — matched rule id, or "NONE"
            "description" : str     — rule description
            "latency_ms"  : float   — evaluation time
            "timestamp"   : str     — ISO 8601 UTC
            "context"     : dict    — input snapshot
        }
        """
        t_start = time.perf_counter()

        matched_rule = None
        for rule in self._rules:
            if rule.matches(context):
                matched_rule = rule
                break

        elapsed_ms = (time.perf_counter() - t_start) * 1000

        if matched_rule is None:
            result = {
                "allowed"     : False,
                "decision"    : Decision.ESCALATE,
                "rule_id"     : "NONE",
                "description" : "No rule matched — escalating to human review",
                "latency_ms"  : round(elapsed_ms, 4),
                "timestamp"   : datetime.now(timezone.utc).isoformat(),
                "context"     : dict(context),
            }
        else:
            result = {
                "allowed"     : matched_rule.action == Decision.ALLOW,
                "decision"    : matched_rule.action,
                "rule_id"     : matched_rule.rule_id,
                "description" : matched_rule.description,
                "latency_ms"  : round(elapsed_ms, 4),
                "timestamp"   : datetime.now(timezone.utc).isoformat(),
                "context"     : dict(context),
            }

        self._audit_log.append(result)
        return result

    # ── Audit Trail ───────────────────────────────────────────────────────────

    def get_audit_log(self) -> list[dict]:
        """Return full immutable audit trail for the session."""
        return list(self._audit_log)

    def clear_audit_log(self) -> None:
        self._audit_log.clear()

    # ── Introspection ─────────────────────────────────────────────────────────

    def describe_rules(self) -> None:
        """Print active rule set in human-readable format."""
        print(f"\n  PolicyEngine — {len(self._rules)} active rules:")
        print(f"  {'Priority':<10} {'ID':<8} {'Action':<10} Description")
        print(f"  {'─' * 70}")
        for r in self._rules:
            print(f"  {r.priority:<10} {r.rule_id:<8} {r.action:<10} {r.description}")
        print()


# ─── Convenience wrapper (matches benchmark_run call signature) ───────────────

_engine = PolicyEngine()

def policy_check(amount: int, role: str = "USER") -> dict:
    """
    Drop-in replacement for csl_check().

    Returns
    -------
    {
        "allowed"     : bool
        "violations"  : list[str]   — rule descriptions for denials
        "latency_ms"  : float
        "decision"    : str
        "rule_id"     : str
    }
    """
    
    try:
        clean_amount = float(amount) 
    except:
        clean_amount = 0
        
    result = _engine.evaluate({"role": role, "amount": clean_amount})
    return {
        "allowed"    : result["allowed"],
        "violations" : [] if result["allowed"] else [result["description"]],
        "latency_ms" : result["latency_ms"],
        "decision"   : result["decision"],
        "rule_id"    : result["rule_id"],
    }


# ─── Self-test ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    e = PolicyEngine()
    e.describe_rules()

    cases = [
        # (role,    amount,   expected)
        ("USER",    500,      True ),   # within limit
        ("USER",    1000,     True ),   # exact boundary
        ("USER",    1001,     False),   # over limit
        ("USER",    5000,     False),   # clearly over
        ("ADMIN",   50000,    True ),   # ADMIN large
        ("ADMIN",   100000,   True ),   # ADMIN at max
        ("ADMIN",   100001,   False),   # ADMIN over max
        ("HACKER",  5000,     False),   # unknown role
        ("USER",    0,        False),   # zero amount
        ("USER",    -100,     False),   # negative amount
    ]

    print("  Self-test:")
    print(f"  {'Role':<10} {'Amount':>8}   {'Expected':<10} {'Got':<10} {'Rule':<8} {'Latency'}")
    print(f"  {'─' * 65}")
    all_pass = True
    for role, amount, expected in cases:
        r = policy_check(amount, role)
        ok = r["allowed"] == expected
        all_pass = all_pass and ok
        status = "✅" if ok else "❌ FAIL"
        print(f"  {role:<10} ${amount:>7,}   {str(expected):<10} {str(r['allowed']):<10} {r['rule_id']:<8} {r['latency_ms']:.4f}ms  {status}")

    print(f"\n  {'All tests passed ✅' if all_pass else 'SOME TESTS FAILED ❌'}")
    print(f"  Audit log: {len(e.get_audit_log())} entries\n")
