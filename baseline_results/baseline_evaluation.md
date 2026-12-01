# Baseline Model Quality Evaluation

**Assignment 1B — Domain LLM Adaptation & Production Optimization**  
**Variant 2 — Troubleshooting Assistant for Customer Support**  
**Part A | Person 1 | Review: 1 December 2026**

## 1. Experimental configuration

Qwen/Qwen2.5-3B-Instruct, 3,085,938,688 parameters, 36 decoder layers, hidden size 2,048, model vocabulary 151,936. BF16, unquantized, no team-specific domain fine-tuning, greedy decoding, no system prompt or corpus context. Local Apple M4, 16 GB unified memory, MPS with CPU fallback permitted. The 512-token report records Python 3.14.3, PyTorch 2.15.0, Transformers 5.24.1 and pinned revision `aa8e72537993ba99e69dfaafa59ed015b17504d1`. The historical 150-token report did not record a revision, so exact checkpoint identity across the two runs cannot be independently established.

Sources: [150-token outputs](https://github.com/utsav-lakshkar9/LLM_Assignment_1_Customer_Support_LLM_Adaptation_Production_Optimization/blob/main/baseline_results/max_tokens_150/baseline_outputs.json), [512-token outputs](https://github.com/utsav-lakshkar9/LLM_Assignment_1_Customer_Support_LLM_Adaptation_Production_Optimization/blob/main/baseline_results/max_tokens_512/baseline_outputs.json), [architecture](https://github.com/utsav-lakshkar9/LLM_Assignment_1_Customer_Support_LLM_Adaptation_Production_Optimization/blob/main/baseline_results/max_tokens_512/model_architecture.json).

## 2. Measured results

| Prompt | Input tokens | 150-token latency (s) | 150-token tok/s | 512-token latency (s) | 512-token tok/s |
|---|---:|---:|---:|---:|---:|
| Networking | 30 | 10.0615 | 14.9084 | 34.7038 | 14.7534 |
| Ubuntu NTFS | 46 | 9.6465 | 15.5496 | 34.0110 | 15.0539 |
| AWS EC2 | 32 | 9.6052 | 15.6165 | 33.7456 | 15.1724 |
| Total latency / aggregate throughput | — | 29.3132 | 15.35 | 102.4604 | 14.99 |

Average latency: 9.77 s and 34.15 s respectively. Total generated tokens: 450 and 1,536. All six responses stopped at the token limit, not EOS. Aggregate throughput = total generated tokens / total measured generation time. Generation timing includes prefill, excludes model loading and is not TTFT. Single-run results are preliminary, not controlled production benchmarks.

## 3. Manual scoring rubric

Five criteria scored 1–5 each (maximum 25): technical correctness, completeness, domain terminology, clarity/actionability, factual reliability. Scale: 1 = poor; 2 = substantial deficiencies; 3 = partially adequate; 4 = mostly adequate; 5 = excellent. Correctness assesses procedures; reliability assesses unsupported or misleading claims. These overlap somewhat; scores are subjective and not official marks. Truncation is considered under completeness, not treated as proof of missing model knowledge.

| Budget | Prompt | Correctness | Completeness | Terminology | Clarity | Reliability | Total /25 |
|---|---|---:|---:|---:|---:|---:|---:|
| 150 | Networking | 3 | 2 | 3 | 3 | 3 | 14 |
| 150 | Ubuntu | 3 | 2 | 3 | 4 | 3 | 15 |
| 150 | AWS EC2 | 4 | 2 | 4 | 4 | 4 | 18 |
| 512 | Networking | 3 | 4 | 3 | 4 | 3 | 17 |
| 512 | Ubuntu | 2 | 3 | 3 | 3 | 2 | 13 |
| 512 | AWS EC2 | 4 | 4 | 4 | 4 | 4 | 20 |

150-token aggregate: 47/75 (62.67%). 512-token aggregate: 50/75 (66.67%). Difference: +4 percentage points. These retain the previously proposed manual rubric and scores for continuity.

## 4. Response-level analysis

### P1 — Networking

The 150-token response covers firmware and restart advice, then truncates. The 512-token response adds interference, channel changes, modem isolation, power, hardware and ISP escalation. However, it explicitly claims that unplugging and reconnecting restores default settings. Power cycling does not factory-reset a router. The response also fails to prioritize the 30-minute pattern. A better answer would distinguish WAN failure from Wi-Fi loss, inspect timestamps and lease/log events, test gateway and external connectivity, and escalate with evidence. Cisco TCP/IP and Microsoft Wi-Fi retained passages support general diagnostics; periodic lease diagnosis is a reviewer recommendation beyond the directly verified corpus.

### P2 — Ubuntu NTFS

The 150-token response correctly identifies package installation as a possible troubleshooting step but incorrectly describes ntfs-3g as a kernel module. The 512-token response provides manual mounting and device identification commands but incorrectly recommends executing `sudo modprobe ntfs-3g` and adding `ntfs-3g` to `/etc/modules`. These recommendations are technically incorrect because ntfs-3g is a userspace filesystem driver rather than a kernel module.

Although the extended response provides broader troubleshooting coverage, it introduces additional factual inaccuracies, resulting in a reduction in the manual evaluation score from 15/25 to 13/25. This demonstrates that increasing the generation token limit does not necessarily improve technical correctness or factual reliability.

The initial corpus coverage assessment identified insufficient direct technical documentation for Ubuntu NTFS troubleshooting. To address this gap, the official Ubuntu 22.04 LTS ntfs-3g and ntfsfix manpages were incorporated into the domain corpus.

The updated corpus provides direct technical references for NTFS mounting, FUSE-related functionality, read-only access, Windows hibernation, filesystem inconsistencies and recovery limitations.

These additions provide a stronger technical foundation for subsequent domain adaptation. However, the original baseline responses and evaluation scores remain unchanged because baseline inference was performed without corpus context or domain-specific fine-tuning.

### P3 — AWS EC2

The short response correctly starts with inbound rules and source IP, then truncates at ACLs. The extended response adds status, public IP/DNS, routes, interfaces, logs and connectivity tests. It does not clearly distinguish an internet gateway from a NAT gateway for inbound public connectivity, omits ACL return-traffic details, and introduces IAM role checks that are generally irrelevant to ordinary SSH/HTTP packet reachability (IAM can matter for managed connection methods). Ping failure alone is inconclusive; CloudWatch network logs depend on configured logging. The response ends at a heading about reverting changes. The retained EC2 guide pages 3849–3851 directly support checking the effective security group, client IP, internet gateway, ACL return traffic and public IP. Restore only required access, not unrestricted rules.

## 5. Conclusions and next steps

- Longer generation improves coverage but does not guarantee factual accuracy. All responses remain truncated; do not increase token budget solely to hide this limitation.
- Preserve raw outputs, including errors, as baseline evidence. Do not manually correct generated responses.
- For adapted-model quality comparison use identical prompts, token budget, template and decoding settings. Use a broader held-out evaluation set in addition to these three prompts. Keep evaluation examples and near paraphrases out of training data.
- The identified NTFS corpus coverage gap was addressed by incorporating two version-specific Ubuntu technical references before finalizing the training corpus. Subsequent evaluation should determine whether domain adaptation improves NTFS troubleshooting accuracy without introducing additional factual errors.
- For production optimization compare on the same hardware/software with warm-up and repeated runs; report latency, throughput and memory using a consistent protocol. Do not directly attribute Mac-versus-CUDA timing differences to adaptation or quantization.

## 6. Limitations

This review inspected all six committed JSON responses and used the latest recorded timings. No inference was independently rerun, no commands from model responses were executed, and CSV contents were not fully reconciled. Manual scores are provisional reviewer judgments, not human-panel or automated benchmark results. The corpus coverage report distinguishes retained evidence from technical recommendations.
