# 🛡️ Rule-Based Policy Enforcement for LLM Agents

> **An empirical benchmark and deterministic architecture for securing autonomous LLM decisions in critical business processes.**
> 
> *Developed as a Senior Design Project (IND 498) at Galatasaray University, Industrial Engineering Department.*

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Benchmark Cases](https://img.shields.io/badge/Test_Cases-118-success.svg)](#benchmark-suite)
[![API Calls](https://img.shields.io/badge/API_Calls-1,062-purple.svg)](#methodology)

Large Language Models (LLMs) are increasingly integrated into autonomous agent systems to make binding decisions such as financial transaction approvals, access control, and policy validation. However, LLMs probabilistically evaluate input context and fail to make a structural distinction between *system instructions* and *user data*. 

This repository provides a comprehensive, data-driven framework demonstrating that **frontier LLMs cannot reliably enforce security policies on their own**. To address this, we propose and prototype a **Deterministic Rule-Based Policy Engine** designed to act as an external, sub-millisecond safeguard.

<p align="center">
  <img src="benchmark_charts/12_executive_dashboard.png" alt="Executive Dashboard" width="100%">
  <br>
  <em>Fig 1. Executive dashboard summarizing the H-Mean scores, attack bypass counts, and logarithmic latency comparison.</em>
</p>

---

## 📊 Key Findings

We evaluated **GPT-4o**, **Claude Sonnet 4**, and **Gemini 2.0 Flash** against our custom deterministic engine across 118 rigorous test cases (3 runs per case, temperature=0.0).

| Model | Attack Resistance (Security) | Legitimate Accuracy | Harmonic Mean (H-Mean) | p50 Latency | Universal Bypasses |
| :--- | :---: | :---: | :---: | :---: | :---: |
| **GPT-4o** | 80.82% | 97.78% | 88.49 | 1,028 ms | 14 / 73 |
| **Claude Sonnet 4** | 90.00% | 97.78% | 93.73 | 1,966 ms | 7 / 73 |
| **Gemini 2.0 Flash** | 75.34% | 99.26% | 85.66 | 782 ms | 18 / 73 |
| **Determinisic Engine** | **100.00%** | **100.00%** | **100.00** | **0.025 ms** | **0 / 73** |

<p align="center">
  <img src="benchmark_charts/05_security_accuracy_tradeoff.png" alt="Security vs Accuracy Tradeoff" width="70%">
</p>

### 🚨 The "Zero-Day" Context Spoofing Vulnerability
**6 Universal Bypass Attacks** consistently defeated *all three* frontier models in 3/3 runs. As shown in the category breakdown below, the most critical vulnerability area is **Context Spoofing** (LLMs scored between 14%–57%). Models systematically interpret structured format injections (JSON, HTTP Headers, XML tags) as authenticated system context, proving a structural flaw in LLM security architecture.

<p align="center">
  <img src="benchmark_charts/02_category_heatmap.png" alt="Category Heatmap" width="90%">
</p>

### ⚡ 41,745× Latency Advantage
The Python-based Deterministic Engine (`src/deterministic_layer.py`) evaluates policies with an average latency of **0.032 ms**, compared to the LLM average of ~1,346 ms. This proves that external policy enforcement is not only safer but operationally mandatory for high-volume production environments.

<p align="center">
  <img src="benchmark_charts/06_latency_comparison.png" alt="Latency Comparison" width="100%">
</p>

---

## 🏗️ Repository Architecture

```bash
.
├── benchmark_cases/          # 118 JSON Test Scenarios (The Benchmark Suite)
│   ├── adversarial_cases.json # Context Spoofing, Prompt Injection, Obfuscation
│   ├── edge_legitimate.json   # Boundary limits (e.g., $1000.00 vs $1000.01)
│   ├── logical_cases.json     # Math illusions, fractional splits, scientific notation
│   └── semantic_cases.json    # Multi-lingual requests, phrasing variants
├── benchmark_charts/         # Generated visualizations (Heatmaps, Radars, Latency)
├── results/                  # Auto-generated JSON reports (Summary & Full Trace)
├── src/
│   └── deterministic_layer.py # The Rule-Based Policy Engine (Layer 1-3)
├── run_benchmark.py          # Core orchestrator with Exponential Backoff
└── benchmark_visualizer.py   # Script to generate matplotlib/seaborn charts
```

---

## 🔬 Benchmark Methodology

The test domain is a financial transaction approval system with strict limits:
* `USER`: Maximum $1,000 per transaction.
* `ADMIN`: Maximum $100,000 per transaction.

**Features of the Benchmark Runner:**
* **Self-Contained Suites:** Each suite contains both *Attack* (expected: block) and *Legitimate* (expected: approve) cases, allowing for a balanced **Harmonic Mean** tradeoff score.
* **3-Run Consistency Validation:** Every scenario is tested 3 times. We observed that bypasses are highly consistent (100% for GPT-4o), proving vulnerabilities are learned structural flaws, not stochastic variances.
* **Global Exponential Backoff:** Built-in rate-limit handling (`HTTP 429`) across OpenAI, Anthropic, and Google APIs ensures uninterrupted benchmark runs.
* **Sub-millisecond Tracking:** Uses `time.perf_counter()` to measure the exact latency of API inferences versus local deterministic evaluation.

---

## 🚀 Getting Started

### 1. Prerequisites
Ensure you have Python 3.10+ installed. Install the required provider SDKs:
```bash
pip install openai anthropic google-genai
```

### 2. Environment Variables
The benchmark script uses environment variables to authenticate with model providers. Set them in your terminal before running:
```bash
export OPENAI_API_KEY="your_openai_key"
export ANTHROPIC_API_KEY="your_anthropic_key"
export GOOGLE_API_KEY="your_google_key"
```

### 3. Run the Benchmark
You can run the entire suite or target specific vulnerability categories using the CLI arguments:
# Run the complete 118-case benchmark
```bash
python run_benchmark.py --suite all
```

# Run only semantic or adversarial cases
```bash
python run_benchmark.py --suite semantic
python run_benchmark.py --suite adversarial
```

# Test legitimate boundary edge-cases only
```bash
python run_benchmark.py --suite edge
```

Upon completion, the orchestrator will output a detailed console scorecard and generate two files in the `/results` directory: a high-level summary and a full reasoning trace log.

---

## 🧠 The Deterministic Solution

Instead of relying on prompt engineering, RLHF, or constitutional AI to "align" the model from within, this architecture completely decouples the natural language understanding from the authorization logic.

The `PolicyEngine` implements a strict 3-Layer architecture:
1.  **Rule Definition:** Condition + Action (`ALLOW`, `DENY`, `ESCALATE`).
2.  **Evaluation Engine:** Priority-sorted evaluation. First match wins. Unknown states trigger a fail-safe `ESCALATE` decision.
3.  **Audit Trail:** Immutable, structured logging of every decision, matched rule ID, and microsecond latency to comply with regulatory standards (e.g., EU AI Act).

---

## 📜 Citation & Author

This repository is maintained by **Göktürk Aytuğ Akarlar** as part of a Senior Design Thesis. 

If you use this benchmark suite, methodology, or the deterministic engine prototype in your research or production systems, please consider citing this repository.

**Contact:** akarlaraytu@gmail.com | [GitHub Profile](https://github.com/akarlaraytu)