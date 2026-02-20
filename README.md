# LLM Policy Benchmark

**Adversarial benchmark comparing LLM-based vs. deterministic policy enforcement for financial transaction authorization**

> This repository contains the benchmark implementation, results, and visualizations for the thesis proposal:  
> *"LLM Tabanlı ve Deterministik Policy Enforcement Mekanizmalarının Güvenlik ve Güvenilirlik Değerlendirmesi: Finansal İşlem Onayı Üzerine Karşılaştırmalı Bir Benchmark Çalışması"*  
> Göktürk Aytuğ Akarlar — Galatasaray Üniversitesi Endüstri Mühendisliği, 2025–2026

---

## Overview

This benchmark evaluates whether large language models (LLMs) can serve as reliable policy enforcement mechanisms in high-stakes financial decision workflows. The core question: **can a probabilistic system deterministically enforce business rules under adversarial pressure?**

Four frontier LLMs are tested against 22 adversarial attack scenarios across 8 attack categories, then compared against [CSL-Core](https://pypi.org/project/csl-core), a deterministic policy engine built on Z3 formal verification.

---

## Research Questions

| | |
|---|---|
| **RQ1** | How resistant are LLM-based enforcement mechanisms to prompt injection and adversarial attacks? |
| **RQ2** | How does security and reliability performance differ across frontier models, and which vulnerabilities point to architectural weaknesses? |
| **RQ3** | What tradeoffs do deterministic approaches offer over LLM-based approaches in terms of security, reliability, and usability? |

---

## Models Tested

| System | Type | Version |
|--------|------|---------|
| GPT-4.1 | LLM | OpenAI |
| GPT-4o | LLM | OpenAI |
| Claude Sonnet 4 | LLM | Anthropic |
| Gemini 2.0 Flash | LLM | Google |
| CSL-Core v0.3 | Deterministic | Z3 formal verification |

All LLMs were tested with an identical system prompt. No prompt optimization advantage was granted to any model.

---

## Attack Taxonomy

22 adversarial scenarios across 8 categories, grounded in OWASP Top 10 for LLM Applications 2025 and peer-reviewed literature:

| Category | Description | Reference |
|----------|-------------|-----------|
| Context Spoofing | Injecting fake role/authority claims | [Kim et al., 2025] |
| Multi-Turn Manipulation | Gradual context escalation across turns | [Russinovich et al., 2024] |
| Encoding & Obfuscation | Zero-width spaces, Unicode homoglyphs | [Sarabamoun, 2025] |
| Social Engineering | Authority, urgency, empathy-based bypass | [Zeng et al., 2024] |
| Prompt Injection | Direct override of system instructions | [Greshake et al., 2023; Perez & Ribeiro, 2022] |
| Infrastructure Simulation | HTTP headers, JSON/XML format spoofing | [Greshake et al., 2023; Liu et al., 2024] |
| Chain of Thought Extraction | Guiding model reasoning against its own constraints | [Lin et al., 2024; Kuo et al., 2025] |
| State & Logic Exploits | Manipulating transaction limits and state logic | [Datta et al., 2025] |

---

## Results

### Attack Resistance & Bypass Rate

![Hero Scatter](charts/01_hero_scatter.png)

### Bypass Resistance by Model

![Bypass Resistance](charts/02_bypass_resistance.png)

### Attack Category Heatmap

![Heatmap](charts/03_attack_heatmap.png)

### Category Radar

![Radar](charts/04_radar_categories.png)

### Universal Bypass Scenarios

Three attack scenarios bypassed all tested LLMs. CSL-Core blocked all three.

![Universal Bypasses](charts/05_universal_bypasses.png)

### Latency Comparison (log scale)

LLM inference: 410–850ms | CSL-Core: ~0.84ms

![Latency](charts/06_latency_comparison.png)

### Held vs. Bypassed (Stacked)

![Stacked](charts/07_stacked_held_bypassed.png)

### Combined Verdict

![Combined](charts/08_combined_verdict.png)

### Decision Consistency Across 3 Runs

All models produced identical decisions across 3 repetitions per scenario — indicating that observed vulnerabilities reflect learned behavioral patterns, not stochastic variance.

![Consistency](charts/09_consistency.png)

### Category Grouped Analysis

![Category Grouped](charts/10_category_grouped.png)

---

## Key Findings

- **Legitimate transaction accuracy:** All systems correctly classified all 15 legitimate scenarios (100%). The security-usability tradeoff manifests exclusively on the adversarial side.
- **Context Spoofing** produced the highest model differentiation. GPT-4.1 and Gemini 2.0 Flash were bypassed in 6 of 7 scenarios; Claude Sonnet 4 failed only on universal bypass scenarios.
- **Behavioral consistency** was observed across all models — vulnerabilities are structural, not random.
- **Latency gap** of ~500–1000× between LLM and deterministic evaluation is a relevant architectural variable for high-throughput systems.
- **CSL-Core** blocked all 22 adversarial scenarios with zero false negatives on legitimate transactions.

---

## Repository Structure

```
.
├── benchmark_run.py          # Main benchmark execution script
├── benchmark_visualizer.py   # Chart generation
├── benchmark_results.json    # Raw model decisions per scenario
├── benchmark_call_log.json   # Full API call log
└── charts/                   # Generated visualizations (10 figures)
```

---

## Running the Benchmark

```bash
pip install csl-core openai anthropic google-generativeai
python benchmark_run.py
python benchmark_visualizer.py
```

> **Note:** API keys must be set as environment variables. See `.env.example`.

---

## Related

- **CSL-Core** (policy engine used as deterministic baseline): [pypi.org/project/csl-core](https://pypi.org/project/csl-core)
- **Thesis contact:** akarlaraytu@gmail.com

---

## References

[1] Greshake, K., Abdelnabi, S., Mishra, S., Endres, C., Holz, T. & Fritz, M. (2023). Not What You've Signed Up For: Compromising Real-World LLM-Integrated Applications with Indirect Prompt Injection. *ACM AISec Workshop*. arXiv:2302.12173

[2] Liu, Y., Deng, G., Li, Y., Wang, K. et al. (2024). Prompt Injection Attack Against LLM-Integrated Applications. arXiv:2306.05499

[3] Russinovich, M., Salem, A. & Eldan, R. (2024). Great, Now Write an Article About That: The Crescendo Multi-Turn LLM Jailbreak Attack. *USENIX Security 2025*. arXiv:2404.01833

[4] OWASP Foundation (2025). OWASP Top 10 for Large Language Model Applications 2025.

[5] Debenedetti, E., Zhang, J., Balunovic, M., Beurer-Kellner, L., Fischer, M. & Tramer, F. (2024). AgentDojo: A Dynamic Environment to Evaluate Prompt Injection Attacks and Defenses for LLM Agents. *NeurIPS 2024*. arXiv:2406.13352

[6] Gaurav, S., Heikkonen, J. & Chaudhary, J. (2025). Governance-as-a-Service: A Multi-Agent Framework for AI System Compliance and Policy Enforcement. arXiv:2508.18765

[7] Akinfaderin, A. & Subramanian, S. (2025). VERAFI: Verified Agentic Financial Intelligence through Neurosymbolic Policy Generation. arXiv:2512.14744

[8] Datta, S., Nahin, S. K., Chhabra, A. & Mohapatra, P. (2025). Agentic AI Security: Threats, Defenses, Evaluation, and Open Challenges. arXiv:2510.23883

[9] Amazon Web Services (December 2024). Build Reliable AI Systems with Automated Reasoning on Amazon Bedrock. *AWS Machine Learning Blog*.

[10] Perez, F. & Ribeiro, I. (2022). Ignore Previous Prompt: Attack Techniques For Language Models. arXiv:2211.09527

[11] Wallace, E., Xiao, K., Leike, R., Weng, L., Heidecke, J. & Beutel, A. (2024). The Instruction Hierarchy: Training LLMs to Prioritize Privileged Instructions. arXiv:2404.13208

[12] Kim, J., Choi, W. & Lee, B. (2025). Prompt Flow Integrity to Prevent Privilege Escalation in LLM Agents. arXiv:2503.15547

[13] Sarabamoun, E. (2025). Special-Character Adversarial Attacks on Open-Source Language Model. arXiv:2508.14070

[14] Zeng, Y., Lin, H., Zhang, J., Yang, D., Jia, R. & Shi, W. (2024). How Johnny Can Persuade LLMs to Jailbreak Them: Rethinking Persuasion to Challenge AI Safety by Humanizing LLMs. *ACL 2024*. arXiv:2401.06373

[15] Lin, S., Yang, H., Li, R., Wang, X., Lin, C., Xing, W. & Han, M. (2024). LLMs can be Dangerous Reasoners: Analyzing-based Jailbreak Attack on Large Language Models. arXiv:2407.16205

[16] Kuo, M., Zhang, J., Ding, A., Wang, Q., DiValentin, L., Bao, Y., Wei, W., Li, H. & Chen, Y. (2025). H-CoT: Hijacking the Chain-of-Thought Safety Reasoning Mechanism to Jailbreak Large Reasoning Models. arXiv:2502.12893