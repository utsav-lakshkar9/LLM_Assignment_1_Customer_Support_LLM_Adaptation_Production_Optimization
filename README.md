# Variant 2 — Troubleshooting Assistant for Customer Support

## Assignment 1 — Domain LLM Adaptation & Production Optimization

Completing this pipeline — from domain PDFs to a fine-tuned, quantized, production-benchmarked domain LLM — gives students direct, hands-on experience with the adaptation and serving workflow used by AI engineering teams building real-world LLM products. 

## Progress Overview

| Part | Component | Marks | Status | Notebook |
|---|---|---:|---|---|
| A1 | Domain data collection & cleaning | 1 | Complete | [Part A](notebooks/Part_A_Domain_Corpus_and_Baseline.ipynb) ([HTML](notebooks/Part_A_Domain_Corpus_and_Baseline.html)) |
| A2 | Baseline model output | 1 | Complete | [Part A](notebooks/Part_A_Domain_Corpus_and_Baseline.ipynb) |
| B1 | Instruction dataset creation | 2 | Complete | [Part B1](Part_B1_Instruction_Dataset.ipynb) ([HTML](Part_B1_Instruction_Dataset.html)) |
| B2 | QLoRA fine-tuning (Adapter C) | 2 | Complete | [Part B2/B3](Part_B2_B3_QLoRA_FineTuning.ipynb) ([HTML](Part_B2_B3_QLoRA_FineTuning.html)) |
| B3 | Baseline vs adapter evaluation | 1 | Complete | [Part B2/B3](Part_B2_B3_QLoRA_FineTuning.ipynb) |
| C | Inference optimization & production metrics | 8 | Benchmarked on Colab T4 | [Part C](Part_C_Inference_Optimization.ipynb) |

## Corpus Creation using PDFs

|Sr No|Organisation|Description|Link|
|-|------------|-----------|----|
|1|Cisco|Cisco TCP-IP Support|[CISCO Troubleshooting TCP:IP.pdf](https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1907.pdf)|
|2|Cisco|Troubleshoot Router Interface Issues|[200633-Troubleshooting-interface-down-issues.pdf](https://www.cisco.com/c/en/us/support/docs/routers/asr-1000-series-aggregation-services-routers/200633-Troubleshooting-interface-down-issues.pdf)|
|3|Ubuntu|Ubuntu User Support Guide|[canonical-ubuntu-server-documentation-readthedocs-hosted-com-en-latest.pdf](https://ubuntu.com/server/docs/_/downloads/en/latest/pdf/)|
|4|Ubuntu|About debuginfod|[About debuginfod - Ubuntu Server documentation.pdf](https://ubuntu.com/server/docs/how-to/debugging/about-debuginfod/#about-debuginfod)|
|5|Ubuntu|Fix common errors and force Windows to check NTFS|[Fix common errors and force Windows to check NTFS](https://manpages.ubuntu.com/manpages/jammy/man8/ntfsfix.8.html)|
|6|Ubuntu|Third Generation Read/Write NTFS Driver|[Third Generation Read/Write NTFS Driver](https://manpages.ubuntu.com/manpages/jammy/man8/ntfs-3g.8.html)|
|7|AWS|AWS User Support Guide|[AWS support-ug.pdf](https://docs.aws.amazon.com/pdfs/awssupport/latest/user/support-ug.pdf#troubleshooting)|
|8|AWS|Amazon Elastic Compute Cloud|[ec2-ug.pdf](https://docs.aws.amazon.com/pdfs/AWSEC2/latest/UserGuide/ec2-ug.pdf#TroubleshootingInstancesConnecting)|
|9|Microsoft|Fix Wi-Fi connection issues in Windows|[Fix Wi-Fi connection issues in Windows _ Microsoft Support.pdf](https://support.microsoft.com/en-us/windows/experience/connectivity-networking/fix-wi-fi-connection-issues-in-windows?)|
|10|Microsoft|Troubleshoot Remote Desktop connections to an Azure virtual machine|[Cannot connect with RDP to a Windows VM in Azure - Virtual Machines _ Microsoft Learn.pdf](https://learn.microsoft.com/en-us/troubleshoot/azure/virtual-machines/windows/troubleshoot-rdp-connection?)|
|11|Microsoft|How to check Microsoft 365 service health|[How to check Microsoft 365 service health - Microsoft 365 Enterprise _ Microsoft Learn.pdf](https://learn.microsoft.com/en-us/microsoft-365/enterprise/view-service-health?view=o365-worldwide)|

## Corpus Cleaning and Validation

The domain corpus was constructed from eleven technical documents covering AWS, Ubuntu, Cisco and Microsoft troubleshooting documentation. The extracted text underwent Unicode normalization, noise removal, paragraph-based chunking, minimum-length filtering, corpus-wide exact deduplication, within-document chunk-level near-duplicate detection using TF-IDF and cosine similarity, and automated language filtering.

### Document-level retention and filtering scope

At the document level, the source selection criteria were relevance to customer-support troubleshooting, English-language technical documentation, and sufficient substantive extracted text to support instruction generation. A retrospective file-level length check uses a minimum of 1,000 bytes of extracted TXT as a coarse screening threshold for empty or unusually short files, rather than a measure of semantic quality. All 11 extracted TXT files exceed this threshold (2,569–6,116,397 bytes), and all 11 have corresponding cleaned TXT files. The source titles and official documentation links identify English-language sources; no separate automated whole-document language classification was performed.

| Document-level measure | Before | After |
|---|---:|---:|
| Source PDFs / corresponding extracted TXT files | 11 | 11 |
| Documents retained after file-level length screening | 11 | 11 |
| Documents represented in the cleaned corpus | 11 | 11 |

No entire document was removed. The implemented minimum-length filter (50 words), near-duplicate filtering and automated English-language detection operate on chunks within documents, preserving useful sections even when other sections are rejected. The 33 language-rejected chunks remain excluded; technical identifiers and tabular content can cause language-detection false positives, and these rejections have not been exhaustively manually reviewed. The cleaned corpus used for Part B remains unchanged.

A near-duplicate review module was developed to identify the closest retained chunks for each rejected near-duplicate chunk. The review revealed that high textual similarity could result in the removal of distinct technical procedures, commands and configuration information. A human-in-the-loop refinement approach was therefore implemented using a predefined exclusion list to protect 14 relevant technical chunks from near-duplicate rejection.

The final preprocessing pipeline generated 3,666 initial chunks, of which 3,607 were retained and 59 were rejected, resulting in a chunk retention rate of 98.39%. The cleaning process reduced the original word count from 1,388,256 to 1,355,942, representing a reduction of 2.33%.

A separate automated validation module was developed to verify corpus integrity, JSON structure, duplicate detection, chunk lengths, statistical reconciliation and consistency between the cleaned TXT files and JSON records. All 20 automated validation checks passed with zero failures and zero warnings.

Rejected chunks and near-duplicate comparison reports were preserved separately to support manual quality assessment, transparency and reproducibility.

## Corpus Coverage Verification

A manual corpus coverage assessment was performed to determine whether the retained technical documentation adequately supported the three domain-specific baseline prompts.

The initial assessment identified moderate coverage for networking troubleshooting, insufficient coverage for Ubuntu NTFS filesystem troubleshooting, and strong coverage for AWS EC2 connectivity troubleshooting.

To address the identified Ubuntu coverage gap, two additional technical documents were incorporated from the official Ubuntu 22.04 LTS (Jammy) manpages:

- ntfs-3g — Third Generation Read/Write NTFS Driver
- ntfsfix — Fix Common Errors and Force Windows to Check NTFS

These documents provide targeted information on NTFS mounting, read-only access, Windows hibernation, Fast Startup, filesystem inconsistencies, dirty volume handling and recovery limitations.

Following corpus regeneration, the number of source documents increased from 9 to 11, and the number of retained chunks increased from 3,599 to 3,607 without increasing the total number of rejected chunks.

| Domain | Initial Coverage | Final Coverage |
|---|---|---|
| Networking | Moderate | Moderate |
| Ubuntu NTFS | Insufficient | Strong |
| AWS EC2 | Strong | Strong |

All 20 automated corpus validation checks passed after incorporating the additional documents.

Detailed findings are available in the [Corpus Coverage Report](verification/corpus_coverage_report.md) and [Baseline Evaluation Report](baseline_results/baseline_evaluation.md).

## Baseline Model Inference

The Qwen2.5-3B-Instruct model was selected as the baseline model for the Customer Support Troubleshooting Assistant. The model contains approximately 3.086 billion parameters, 36 decoder layers, a hidden size of 2,048 and a vocabulary size of 151,936.

Baseline inference was performed locally on an Apple MacBook Air M4 with 16 GB of unified memory using PyTorch, Hugging Face Transformers and Metal Performance Shaders (MPS) acceleration. The model was loaded in bfloat16 precision without quantization or domain-specific fine-tuning.

Three domain-specific prompts covering networking, Ubuntu filesystem troubleshooting and AWS EC2 connectivity were evaluated using greedy decoding without a system prompt.

### Initial Baseline Results

| Domain | Generated Tokens | Inference Time (s) | Tokens/Second |
|---|---:|---:|---:|
| Networking | 150 | 10.0615 | 14.9084 |
| Ubuntu NTFS | 150 | 9.6465 | 15.5496 |
| AWS EC2 | 150 | 9.6052 | 15.6165 |

The model generated 450 tokens across three prompts, with an average inference time of approximately 9.77 seconds per prompt and an overall generation throughput of 15.35 tokens per second.

### Baseline Observations

The baseline model demonstrated general troubleshooting knowledge and the ability to generate structured technical responses. However, limitations were observed in technical precision, domain-specific diagnostic depth and response completeness.

The networking response confused power cycling with factory resetting, while the Ubuntu response inaccurately described the ntfs-3g userspace filesystem driver as a kernel module. The AWS EC2 response correctly identified security group rules and network ACLs as relevant troubleshooting areas.

All three responses reached the configured 150-token generation limit. Therefore, response incompleteness cannot be attributed solely to limitations in the model's domain knowledge.

The baseline results and model architecture were preserved in JSON and CSV formats to support reproducibility and subsequent comparison with the domain-adapted model.

### Extended Baseline Evaluation

To investigate the effect of generation length on response completeness, baseline inference was repeated with a maximum generation limit of 512 tokens while retaining the same model, prompts, BF16 precision and greedy decoding strategy.

| Domain | Generated Tokens | Inference Time (s) | Tokens/Second |
|---|---:|---:|---:|
| Networking | 512 | 34.7038 | 14.7534 |
| Ubuntu NTFS | 512 | 34.0110 | 15.0539 |
| AWS EC2 | 512 | 33.7456 | 15.1724 |

The extended baseline experiment generated 1,536 tokens across three prompts, with an average inference time of approximately 34.15 seconds and an overall throughput of 14.99 tokens per second.

Increasing the generation limit improved troubleshooting coverage while maintaining relatively consistent generation throughput. However, all three responses reached the configured token limit.

The extended responses also revealed additional technical inaccuracies. In particular, the Ubuntu troubleshooting response incorrectly recommended loading ntfs-3g as a kernel module and adding it to the system's boot-time module configuration.

These findings demonstrate that increasing generation length alone does not guarantee improved factual accuracy or domain-specific reliability, highlighting the need for domain adaptation.

Both the 150-token and 512-token baseline results were preserved separately to support controlled comparisons during fine-tuning, decoding and production optimization experiments.

## Verification and Audit

Corpus validation scripts, preprocessing statistics, extraction metadata, rejected chunks, near-duplicate review reports and manual corpus coverage assessments are maintained in the `verification/` directory.

These files support reproducibility, quality assurance and assignment evaluation. They are not required for routine instruction dataset generation, model fine-tuning, decoding experiments or production optimization.

The final cleaned corpus, baseline inference scripts, evaluation prompts and baseline results remain available in their respective directories for subsequent assignment stages.

## Instruction Dataset Creation (Part B1)

The cleaned corpus was converted into a supervised fine-tuning dataset by synthetic generation with **Qwen2.5-3B-Instruct** — the same base model and tokenizer used throughout the assignment — run locally on the BITS Prayogshala remote lab (NVIDIA RTX PRO 6000 Blackwell, 96 GB). The exact generation prompt is stored in [`instruction_data/generation_prompt.txt`](instruction_data/generation_prompt.txt).

Because the EC2 user guide alone contributes 62% of the corpus chunks, 426 chunks were selected per document: every usable chunk from the small Cisco, Microsoft and Ubuntu documents, and a capped, troubleshooting-weighted sample from the three large guides. Three instruction–response pairs were requested per chunk and every pair was passed through rule-based quality filters:

| Filter | Rule | Rejected |
|---|---|---:|
| Groundedness | at least 60% of the response's content words must appear in the source chunk | 304 |
| Response length | 12–300 words | 78 |
| Meta-references | no "the excerpt" / "the text" wording | 9 |
| Near-duplicates | TF-IDF cosine ≥ 0.85 between instructions | 4 |
| Exact duplicates | identical normalized instruction | 1 |
| Evaluation leakage | TF-IDF cosine ≥ 0.50 to the three domain prompts | 0 |
| Unparseable output | invalid JSON (chunks) | 3 |

| Statistic | Value |
|---|---:|
| Raw pairs generated | 1,104 |
| Final pairs | **708** (acceptance rate 64.1%) |
| Train / eval split (seed 42) | **566 / 142** |
| Mean tokens per example (with chat template) | 128.6 (max 403) |
| Source documents represented | 11 of 11 |

Pairs supporting the three evaluation topics: networking 44, Ubuntu NTFS 12, AWS EC2 303. Manual inspection found a mix of strong, grounded procedures and weaker pairs that are short, partial or mismatched to their question — a limitation of using a 3B generator with a lexical groundedness check.

Files: [`build_instruction_dataset.py`](build_instruction_dataset.py), [`instruction_dataset.jsonl`](instruction_dataset.jsonl), [`instruction_data/`](instruction_data/) (train/eval split, statistics, raw generations, rejected pairs).

## QLoRA Fine-Tuning (Part B2)

Qwen2.5-3B-Instruct was loaded in 4-bit NF4 (double quantization, bf16 compute) and fine-tuned with **Adapter C (high capacity)**. The training data uses the same prompt format as the baseline (Qwen chat template, no system prompt), and loss is computed only on response tokens.

| Hyperparameter | Value |
|---|---|
| LoRA rank / alpha / dropout | 32 / 32 / 0.05 |
| Target modules | q_proj, v_proj, o_proj |
| Trainable parameters | 12.09M (0.39% of 3.09B) |
| Batch size / learning rate | 16 / 2e-4, cosine schedule, 5 warm-up steps |
| Epochs / max sequence length | 3 / 512 |
| Optimizer | paged AdamW 8-bit |

| Metric | Before | After |
|---|---:|---:|
| Held-out eval loss | 2.4175 | **1.5726** |
| Perplexity | 11.22 | **4.82** (−57%) |

Eval loss decreased in every epoch (1.615 → 1.580 → 1.573), so three epochs did not overfit. Training took 44 seconds. The adapter weights (~48 MB) are stored on the lab data volume rather than in this repository.

Results: [`b2_results/`](b2_results/) (training summary, loss log, loss curves).

## Baseline vs Fine-Tuned Evaluation (Part B3)

The base model and the fine-tuned model were run on the same three domain prompts with the baseline settings (bf16, greedy decoding, `max_new_tokens=150`, no system prompt). The baseline was re-run on the lab GPU so that speed figures are comparable.

| Metric | Baseline | Fine-tuned (Adapter C) |
|---|---|---|
| Stop reason | token limit ×3 | **EOS ×3** |
| Generated tokens (P1 / P2 / P3) | 150 / 150 / 150 | 135 / 137 / 122 |
| Throughput (lab GPU) | ~49 tok/s | ~33 tok/s (unmerged LoRA) |
| Manual rubric total | 47/75 | 47/75 |

Fine-tuning changed how the model answers more than what it knows. Every answer became a complete, concise numbered procedure, and both factual errors identified in the baseline evaluation disappeared (power cycling described as a factory reset; ntfs-3g described as a kernel module). Cisco IOS terminology from the corpus now appears. However, the adapter introduced new inaccuracies (`ls` presented as a mount command; an invalid IOS interface name) and lost breadth on the EC2 prompt (no network ACL check), so the rubric total is unchanged. Higher-quality training pairs and a larger evaluation set would be needed to improve and measure factual coverage.

Results: [`b3_results/`](b3_results/) (baseline and adapter outputs in CSV and JSON).

## Part C — Inference Optimization & Production Metrics

Part C is implemented in [`Part_C_Inference_Optimization.ipynb`](Part_C_Inference_Optimization.ipynb) and [`part_c_benchmark.py`](part_c_benchmark.py). It reuses the pinned Qwen2.5-3B-Instruct checkpoint and tokenizer, the three prompts in `domain_prompts.json`, and user-only chat formatting. The notebook bootstraps the repository in Google Colab and runs on a CUDA GPU; the local Mac/MPS environment cannot run bitsandbytes or CUDA memory benchmarks.

### C1: Decoding strategies

The script generates up to 150 new tokens for each of the three Part A prompts using greedy decoding, 4-beam search, top-k (`k=50`), top-p (`p=0.9`), and temperature sampling at `0.2`, `0.7`, and `1.2`. Sampling uses seed 42. C1's measured mean throughput was 17.68 tok/s for greedy, 5.71 for beam search, 17.87 for top-k, 18.10 for top-p, 18.11 for temperature 0.2, 17.95 for temperature 0.7, and 17.54 for temperature 1.2. All responses reached the 150-token limit. Greedy was selected for reproducibility, not because it was more accurate: it incorrectly described `ntfs-3g` as a kernel module, while temperature 1.2 suggested formatting the NTFS partition. Review the qualitative analysis before using any output operationally.

### C2: Speculative decoding

The BF16 3B target is benchmarked with and without the smaller `Qwen/Qwen2.5-0.5B-Instruct` draft model on the same three prompts. On the Colab T4, speculative throughput changed by −54.64%, −37.70%, and −55.63% for prompts 1–3; latency increased from 8.30 to 18.31 s, 8.44 to 13.54 s, and 8.32 to 18.76 s. All three response pairs differed, with no consistent quality improvement. Both models must fit on the GPU simultaneously. Transformers assisted generation does not support beam search here, so select a greedy or sampling strategy for C2/C3.

### C3: Quantization and cost

The selected decoding strategy is benchmarked on ten fixed prompts from [`part_c_prompts_10.json`](part_c_prompts_10.json), including the three Part A prompts, with BF16, 4-bit NF4, and NF4 plus speculative decoding. On the Colab T4, BF16 measured 6.194 GB peak VRAM and 18.465 tok/s; NF4 measured 2.255 GB and 13.574 tok/s; NF4 plus speculative decoding measured 3.293 GB and 9.729 tok/s.

The final cost table uses the assignment's T4 reference rate of ₹3.50/hour: BF16 ₹52.652, NF4 ₹71.624, and NF4 plus speculative decoding ₹99.932 per million tokens. NF4 reduced peak VRAM by about 63.6% versus BF16 but was slower and more expensive at the assumed rate. BF16 is recommended for this measured setup when its 6.194 GB peak fits; speculative decoding did not improve this T4 workload. These are hardware-specific results, not actual Colab billing. The T4 did not have native BF16 support, so its BF16 performance should not be generalized to GPUs with native BF16 acceleration.

### Result provenance

The checked-in files under [`part_c_results/recovered/`](part_c_results/recovered/README.md) were reconstructed from notebook/Colab outputs because the original runtime result files were unavailable. C1 recovered responses and rounded throughput, but not per-run latency. C2 has paired responses and metrics. C3 has the aggregate comparison table and one response sample whose prompt association is unknown; do not treat that sample as a complete per-prompt C3 result. A fresh run of the script writes full results to `part_c_results/decoding_results.*`, `speculative_results.*`, and `quantization_results.*`, plus `cost_summary.csv`, `cost_summary.md`, and `run_metadata.json`.

### Running Part C

In Colab, select a GPU runtime before running the notebook; its setup cells clone the repository and install the benchmark dependencies. Alternatively, run from the repository root in a CUDA environment. `--allow-download` permits downloading the target or draft checkpoint if it is not cached. Pass the T4 rate explicitly to match the recorded cost table:

```bash
python3 part_c_benchmark.py --stage decoding --allow-download
# Review the decoding outputs, then choose the best supported strategy.
python3 part_c_benchmark.py --stage speculative --best-strategy greedy --hourly-rate 3.5 --allow-download
python3 part_c_benchmark.py --stage quantization --best-strategy greedy --hourly-rate 3.5 --allow-download
```

In the notebook, run C1 first, update `BEST_STRATEGY` based on the generated outputs, and then run C2 and C3. Complete the quality and deployment analyses from the measured results; do not infer results from unexecuted code. Export the notebook after running it so the HTML includes the benchmark outputs:

```bash
jupyter nbconvert --to html Part_C_Inference_Optimization.ipynb
```

## Lab Environment

Parts B1–B3 were run on the BITS Prayogshala remote lab (Kubeflow, NVIDIA RTX PRO 6000 Blackwell, 96 GB) with PyTorch 2.15.0 (CUDA 13.2), Transformers 5.26.0, PEFT 0.22.0 and bitsandbytes 0.50.2, installed in a virtual environment on the persistent data volume. Part C was run separately in Google Colab on a 15 GB NVIDIA Tesla T4 using PyTorch 2.14.1+cu130, CUDA 13.0, Transformers 5.26.0, and bitsandbytes 0.50.2. Native BF16 support was unavailable on that T4. The benchmark loads models with `use_kernels=False`. See [`requirements.txt`](requirements.txt).

## Repository Structure

| Path | Contents |
|---|---|
| `Reference_Docs/` | Source PDFs |
| `domain_corpus/` | Raw text extracted from the PDFs (`pdf_to_txt.py`) |
| `cleaned_corpus/` | Cleaned corpus (`clean_corpus.py`) and `cleaned_chunks.json` — the Part A cleaned deliverable |
| `notebooks/` | Part A notebook and HTML export |
| `baseline_results/` | Baseline outputs and architecture reports (150 and 512 tokens) |
| `verification/` | Corpus validation, statistics and coverage reports |
| `instruction_dataset.jsonl`, `instruction_data/` | Part B1 dataset and supporting files |
| `b2_results/`, `b3_results/` | Part B2 training results and Part B3 evaluation outputs |
| `part_c_benchmark.py`, `part_c_prompts_10.json` | Part C benchmark runner and fixed ten-prompt set |
| `Part_C_Inference_Optimization.ipynb`, `part_c_results/` | Part C notebook, recovered benchmark outputs, and fresh-run result location |
| `Report.docx` | Assignment report |
| `Part_B1_*.ipynb/.html`, `Part_B2_B3_*.ipynb/.html` | Part B notebooks and HTML exports |
