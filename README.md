# Variant 2 — Troubleshooting Assistant for Customer Support

**Assignment 1 — Domain LLM Adaptation & Production Optimization**

BITS Pilani — M.Tech Artificial Intelligence and Machine Learning

Group Number: 160

| Group Member | Student ID |
|---|---|
| Aparna G | 2025AA05690 |
| Akesh John Koshy | 2025AB05181 |
| Sandya B K | 2025AA05827 |
| Utsav Lakshkar | 2025AA05700 |

## Project Overview

This project implements an end-to-end domain adaptation and inference optimization pipeline for a technical customer support troubleshooting assistant using Qwen2.5-3B-Instruct.

The pipeline covers domain-specific corpus preparation, baseline model evaluation, synthetic instruction dataset generation, parameter-efficient fine-tuning using QLoRA, decoding strategy evaluation, speculative decoding, NF4 quantization and production cost estimation.

Completing this pipeline — from domain PDFs to a fine-tuned, quantized and production-benchmarked domain LLM — provides hands-on experience with the adaptation and serving workflows used by AI engineering teams building real-world LLM products.

**Final report:** [Group160_Assignment1B_Report.pdf](Group160_Assignment1B_Report.pdf)

## Progress Overview

| Part | Component | Marks | Status | Notebook |
|---|---|---|---|---|
| A1 | Domain data collection & cleaning | 1 | Complete | [Part A](notebooks/Part_A_Domain_Corpus_and_Baseline.ipynb) ([HTML](notebooks/Part_A_Domain_Corpus_and_Baseline.html)) |
| A2 | Baseline model output | 1 | Complete | [Part A](notebooks/Part_A_Domain_Corpus_and_Baseline.ipynb) |
| B1 | Instruction dataset creation | 2 | Complete | [Part B1](Part_B1_Instruction_Dataset.ipynb) ([HTML](Part_B1_Instruction_Dataset.html)) |
| B2 | QLoRA fine-tuning (Adapter C) | 2 | Complete | [Part B2/B3](Part_B2_B3_QLoRA_FineTuning.ipynb) ([HTML](Part_B2_B3_QLoRA_FineTuning.html)) |
| B3 | Baseline vs adapter evaluation | 1 | Complete | [Part B2/B3](Part_B2_B3_QLoRA_FineTuning.ipynb) |
| C1 | Decoding strategies and sampling | 3 | Benchmarked | [Part C](Part_C_Inference_Optimization.ipynb) ([HTML](Part_C_Inference_Optimization.html)) |
| C2 | Speculative decoding | 2 | Benchmarked | [Part C](Part_C_Inference_Optimization.ipynb) ([HTML](Part_C_Inference_Optimization.html)) |
| C3 | Quantization and production cost | 3 | Benchmarked | [Part C](Part_C_Inference_Optimization.ipynb) ([HTML](Part_C_Inference_Optimization.html)) |
| Total |  | 15 |  |  |

## Key Experimental Findings

| Metric | Result |
|---|---|
| Source technical documents | 11 |
| Retained corpus chunks | 3,607 |
| Corpus retention rate | 98.39% |
| Accepted instruction–response pairs | 708 |
| Training / evaluation split | 566 / 142 |
| Trainable parameters using QLoRA | 12.09M (0.39%) |
| Evaluation loss reduction | 34.95% |
| Perplexity reduction | 57.04% |
| Natural response completion after fine-tuning | 3/3 |
| Selected decoding strategy | Greedy |
| Highest C3 throughput | 18.465 tokens/s |
| NF4 peak VRAM reduction | 63.59% |
| Lowest estimated cost per million tokens | ₹52.652 |

---

## Part A — Domain Corpus and Baseline Evaluation

### Corpus Creation Using PDFs

The domain corpus was constructed using official technical documentation covering networking, operating systems, cloud infrastructure and enterprise customer support.

| Sr. No. | Organisation | Description | Source |
|---|---|---|---|
| 1 | Cisco | Cisco TCP/IP Support | [TCP/IP Troubleshooting](https://www.cisco.com/en/US/docs/internetworking/troubleshooting/guide/tr1907.pdf) |
| 2 | Cisco | Troubleshoot Router Interface Issues | [Router Interface Troubleshooting](https://www.cisco.com/c/en/us/support/docs/routers/asr-1000-series-aggregation-services-routers/200633-Troubleshooting-interface-down-issues.pdf) |
| 3 | Ubuntu | Ubuntu User Support Guide | [Ubuntu Server Documentation](https://ubuntu.com/server/docs/_/downloads/en/latest/pdf/) |
| 4 | Ubuntu | About debuginfod | [About debuginfod](https://ubuntu.com/server/docs/how-to/debugging/about-debuginfod/#about-debuginfod) |
| 5 | Ubuntu | Fix common errors and force Windows to check NTFS | [ntfsfix](https://manpages.ubuntu.com/manpages/jammy/man8/ntfsfix.8.html) |
| 6 | Ubuntu | Third Generation Read/Write NTFS Driver | [ntfs-3g](https://manpages.ubuntu.com/manpages/jammy/man8/ntfs-3g.8.html) |
| 7 | AWS | AWS User Support Guide | [AWS Support User Guide](https://docs.aws.amazon.com/pdfs/awssupport/latest/user/support-ug.pdf#troubleshooting) |
| 8 | AWS | Amazon Elastic Compute Cloud | [Amazon EC2 User Guide](https://docs.aws.amazon.com/pdfs/AWSEC2/latest/UserGuide/ec2-ug.pdf#TroubleshootingInstancesConnecting) |
| 9 | Microsoft | Fix Wi-Fi connection issues in Windows | [Windows Wi-Fi Troubleshooting](https://support.microsoft.com/en-us/windows/experience/connectivity-networking/fix-wi-fi-connection-issues-in-windows?) |
| 10 | Microsoft | Troubleshoot Remote Desktop connections to an Azure virtual machine | [Azure VM RDP Troubleshooting](https://learn.microsoft.com/en-us/troubleshoot/azure/virtual-machines/windows/troubleshoot-rdp-connection?) |
| 11 | Microsoft | How to check Microsoft 365 service health | [Microsoft 365 Service Health](https://learn.microsoft.com/en-us/microsoft-365/enterprise/view-service-health?view=o365-worldwide) |

### Corpus Cleaning and Validation

The extracted text underwent the following preprocessing operations:

* Unicode normalization and noise removal.
* Paragraph-based chunking.
* Minimum-length filtering.
* Corpus-wide exact deduplication.
* Within-document chunk-level near-duplicate detection using TF-IDF and cosine similarity.
* Automated language filtering.
* Manual review of technically significant near-duplicate passages.
* Corpus integrity validation.

### Document-Level Retention and Filtering Scope

At the document level, the source selection criteria were relevance to customer support troubleshooting, English-language technical documentation and sufficient substantive extracted text to support instruction generation.

A retrospective file-level length check uses a minimum of 1,000 bytes of extracted TXT as a coarse screening threshold for empty or unusually short files rather than a measure of semantic quality.

All 11 extracted TXT files exceed this threshold, with sizes ranging from 2,569 to 6,116,397 bytes. All 11 have corresponding cleaned TXT files.

The source titles and official documentation links identify English-language sources. No separate automated whole-document language classification was performed.

| Document-Level Measure | Before | After |
|---|---|---|
| Source PDFs / corresponding extracted TXT files | 11 | 11 |
| Documents retained after file-level length screening | 11 | 11 |
| Documents represented in the cleaned corpus | 11 | 11 |

No entire document was removed.

The implemented minimum-length filter of 50 words, near-duplicate filtering and automated English-language detection operate on chunks within documents, preserving useful sections even when other sections are rejected.

The 33 language-rejected chunks remain excluded. Technical identifiers and tabular content can cause language-detection false positives, and these rejections have not been exhaustively manually reviewed.

The cleaned corpus used for Part B remains unchanged.

### Near-Duplicate Review

A near-duplicate review module was developed to identify the closest retained chunks for each rejected near-duplicate chunk.

The review revealed that high textual similarity could result in the removal of distinct technical procedures, commands and configuration information.

A human-in-the-loop refinement approach was therefore implemented using a predefined exclusion list to protect 14 relevant technical chunks from near-duplicate rejection.

### Corpus Statistics

| Metric | Value |
|---|---|
| Source documents | 11 |
| Initial chunks | 3,666 |
| Retained chunks | 3,607 |
| Rejected chunks | 59 |
| Chunk retention rate | 98.39% |
| Original word count | 1,388,256 |
| Cleaned word count | 1,355,942 |
| Word count reduction | 2.33% |
| Protected technical chunks | 14 |
| Language-rejected chunks | 33 |
| Automated validation checks | 20 |
| Validation failures | 0 |
| Validation warnings | 0 |

The relatively high retention rate reflects the use of official technical documentation as the primary corpus source.

Language filtering accounted for the largest number of rejected chunks. Manual review of near-duplicate passages helped preserve distinct troubleshooting procedures that would otherwise have been removed due to high textual similarity.

A separate automated validation module was developed to verify corpus integrity, JSON structure, duplicate detection, chunk lengths, statistical reconciliation and consistency between the cleaned TXT files and JSON records.

All 20 automated validation checks passed with zero failures and zero warnings.

Rejected chunks and near-duplicate comparison reports were preserved separately to support manual quality assessment, transparency and reproducibility.

### Corpus Coverage Verification

A manual corpus coverage assessment was performed to determine whether the retained technical documentation adequately supported the three domain-specific baseline prompts.

The initial assessment identified moderate coverage for networking troubleshooting, insufficient coverage for Ubuntu NTFS filesystem troubleshooting and strong coverage for AWS EC2 connectivity troubleshooting.

To address the identified Ubuntu coverage gap, two additional technical documents were incorporated from the official Ubuntu 22.04 LTS (Jammy) manpages:

* ntfs-3g — Third Generation Read/Write NTFS Driver.
* ntfsfix — Fix Common Errors and Force Windows to Check NTFS.

These documents provide targeted information on NTFS mounting, read-only access, Windows hibernation, Fast Startup, filesystem inconsistencies, dirty volume handling and recovery limitations.

Following corpus regeneration, the number of source documents increased from 9 to 11, and the number of retained chunks increased from 3,599 to 3,607 without increasing the total number of rejected chunks.

| Domain | Initial Coverage | Final Coverage |
|---|---|---|
| Networking | Moderate | Moderate |
| Ubuntu NTFS | Insufficient | Strong |
| AWS EC2 | Strong | Strong |

All 20 automated corpus validation checks passed after incorporating the additional documents.

Detailed findings are available in the [Corpus Coverage Report](verification/corpus_coverage_report.md) and [Baseline Evaluation Report](baseline_results/baseline_evaluation.md).

---

## Baseline Model Inference — Part A2

### Model Architecture

Qwen2.5-3B-Instruct was selected as the baseline model for the Customer Support Troubleshooting Assistant.

| Architecture Parameter | Value |
|---|---|
| Model | Qwen/Qwen2.5-3B-Instruct |
| Architecture | Decoder-only Transformer |
| Total parameters | Approximately 3.086 billion |
| Decoder layers | 36 |
| Hidden size | 2,048 |
| Vocabulary size | 151,936 |
| Baseline precision | BF16 |

Baseline inference was performed locally on an Apple MacBook Air M4 with 16 GB of unified memory using PyTorch, Hugging Face Transformers and Metal Performance Shaders (MPS) acceleration.

The model was loaded in bfloat16 precision without quantization or domain-specific fine-tuning.

Three domain-specific prompts covering networking, Ubuntu filesystem troubleshooting and AWS EC2 connectivity were evaluated using greedy decoding without a system prompt.

### Initial Baseline Results

| Domain | Generated Tokens | Inference Time (s) | Tokens/Second |
|---|---|---|---|
| Networking | 150 | 10.0615 | 14.9084 |
| Ubuntu NTFS | 150 | 9.6465 | 15.5496 |
| AWS EC2 | 150 | 9.6052 | 15.6165 |

The model generated 450 tokens across three prompts, with an average inference time of approximately 9.77 seconds per prompt and an overall generation throughput of 15.35 tokens per second.

### Baseline Observations

The baseline model demonstrated general troubleshooting knowledge and the ability to generate structured technical responses. However, limitations were observed in technical precision, domain-specific diagnostic depth and response completeness.

The networking response confused power cycling with factory resetting, while the Ubuntu response inaccurately described the ntfs-3g userspace filesystem driver as a kernel module.

The AWS EC2 response correctly identified security group rules and network ACLs as relevant troubleshooting areas.

All three responses reached the configured 150-token generation limit. Therefore, response incompleteness cannot be attributed solely to limitations in the model’s domain knowledge.

The baseline results and model architecture were preserved in JSON and CSV formats to support reproducibility and subsequent comparison with the domain-adapted model.

### Extended Baseline Evaluation

To investigate the effect of generation length on response completeness, baseline inference was repeated with a maximum generation limit of 512 tokens while retaining the same model, prompts, BF16 precision and greedy decoding strategy.

| Domain | Generated Tokens | Inference Time (s) | Tokens/Second |
|---|---|---|---|
| Networking | 512 | 34.7038 | 14.7534 |
| Ubuntu NTFS | 512 | 34.0110 | 15.0539 |
| AWS EC2 | 512 | 33.7456 | 15.1724 |

The extended baseline experiment generated 1,536 tokens across three prompts, with an average inference time of approximately 34.15 seconds and an overall throughput of 14.99 tokens per second.

Increasing the generation limit improved troubleshooting coverage while maintaining relatively consistent generation throughput. However, all three responses reached the configured token limit.

The extended responses also revealed additional technical inaccuracies. In particular, the Ubuntu troubleshooting response incorrectly recommended loading ntfs-3g as a kernel module and adding it to the system’s boot-time module configuration.

These findings demonstrate that increasing generation length alone does not guarantee improved factual accuracy or domain-specific reliability, highlighting the need for domain adaptation.

Both the 150-token and 512-token baseline results were preserved separately to support controlled comparisons during fine-tuning, decoding and production optimization experiments.

### Verification and Audit

Corpus validation scripts, preprocessing statistics, extraction metadata, rejected chunks, near-duplicate review reports and manual corpus coverage assessments are maintained in the `verification/` directory.

These files support reproducibility, quality assurance and assignment evaluation. They are not required for routine instruction dataset generation, model fine-tuning, decoding experiments or production optimization.

The final cleaned corpus, baseline inference scripts, evaluation prompts and baseline results remain available in their respective directories for subsequent assignment stages.

---

## Part B1 — Instruction Dataset Creation

The cleaned corpus was converted into a supervised fine-tuning dataset through synthetic generation with Qwen2.5-3B-Instruct, the same base model and tokenizer used throughout the assignment.

Instruction generation was performed on the BITS Prayogshala remote lab using an NVIDIA RTX PRO 6000 Blackwell GPU with 96 GB VRAM.

The exact generation prompt is stored in `instruction_data/generation_prompt.txt`.

### Dataset Generation Methodology

Because the EC2 user guide alone contributes approximately 62% of the corpus chunks, a document-aware sampling strategy was used.

A total of 426 chunks were selected, including every usable chunk from the smaller Cisco, Microsoft and Ubuntu documents and a capped, troubleshooting-weighted sample from the three large guides.

Three instruction–response pairs were requested per chunk, and every generated pair was passed through rule-based quality filters.

### Quality Filtering

| Filter | Rule | Rejected |
|---|---|---|
| Groundedness | At least 60% of the response’s content words must appear in the source chunk | 304 |
| Response length | 12–300 words | 78 |
| Meta-references | No references to “the excerpt” or “the text” | 9 |
| Near-duplicates | TF-IDF cosine similarity ≥ 0.85 between instructions | 4 |
| Exact duplicates | Identical normalized instruction | 1 |
| Evaluation leakage | TF-IDF cosine similarity ≥ 0.50 to the three domain prompts | 0 |
| Unparseable output | Invalid JSON | 3 chunks |

### Dataset Statistics

| Statistic | Value |
|---|---|
| Selected source chunks | 426 |
| Raw pairs generated | 1,104 |
| Accepted pairs | 708 |
| Rejected pairs | 396 |
| Acceptance rate | 64.1% |
| Training examples | 566 |
| Evaluation examples | 142 |
| Train/evaluation split | 80:20 |
| Random seed | 42 |
| Mean tokens per example with chat template | 128.6 |
| Maximum tokens per example | 403 |
| Source documents represented | 11 of 11 |

### Evaluation Topic Coverage

| Domain | Supporting Instruction Pairs |
|---|---|
| Networking | 44 |
| Ubuntu NTFS | 12 |
| AWS EC2 | 303 |

### Observations

The groundedness filter rejected the largest number of generated instruction pairs, demonstrating the importance of quality screening during synthetic dataset generation.

Manual inspection found a mixture of strong, grounded troubleshooting procedures and weaker pairs that were short, partial or mismatched to their questions.

This represents a limitation of using a 3B instruction generator with a lexical groundedness check. Lexical overlap does not guarantee factual correctness or semantic consistency.

The dataset also demonstrates an imbalance toward AWS EC2 troubleshooting. Improved document balancing, expert validation and semantic groundedness assessment could strengthen future versions of the dataset.

### Supporting Files

* `build_instruction_dataset.py`
* `instruction_dataset.jsonl`
* `instruction_data/` — Training/evaluation split, statistics, raw generations, generation prompt and rejected pairs.
* `Part_B1_Instruction_Dataset.ipynb`
* `Part_B1_Instruction_Dataset.html`

---

## Part B2 — QLoRA Fine-Tuning

Qwen2.5-3B-Instruct was loaded in 4-bit NF4 with double quantization and BF16 computation and fine-tuned using Adapter C — High Capacity.

The training data uses the same prompt format as the baseline, consisting of the Qwen chat template without a system prompt.

Loss is computed only on response tokens.

### Training Configuration

| Hyperparameter | Value |
|---|---|
| Adapter | C — High Capacity |
| LoRA rank | 32 |
| LoRA alpha | 32 |
| LoRA dropout | 0.05 |
| Target modules | q_proj, v_proj, o_proj |
| Trainable parameters | 12.09M |
| Trainable parameter percentage | 0.39% of approximately 3.09B |
| Batch size | 16 |
| Learning rate | 2e-4 |
| Learning rate scheduler | Cosine |
| Warm-up steps | 5 |
| Epochs | 3 |
| Maximum sequence length | 512 |
| Optimizer | Paged AdamW 8-bit |
| Quantization | 4-bit NF4 |
| Double quantization | Enabled |
| Compute precision | BF16 |
| Training duration | Approximately 44 seconds |

### Adapter Selection Justification

Adapter C was selected to provide greater adaptation capacity for technical terminology, structured troubleshooting procedures and domain-specific response patterns while retaining the computational benefits of parameter-efficient fine-tuning.

Only one adapter configuration was trained, as required by the assignment. Comparative superiority over the alternative adapter configurations was not experimentally established.

### Training Results

| Metric | Before Fine-Tuning | After Fine-Tuning | Improvement |
|---|---|---|---|
| Held-out evaluation loss | 2.4175 | 1.5726 | 34.95% |
| Perplexity | 11.22 | 4.82 | 57.04% |

### Epoch-Wise Evaluation Loss

| Epoch | Evaluation Loss |
|---|---|
| Before training | 2.4175 |
| Epoch 1 | 1.615 |
| Epoch 2 | 1.580 |
| Epoch 3 | 1.573 |

Evaluation loss decreased during every measured epoch, providing no observed evidence of overfitting within the three-epoch training run.

The majority of the improvement occurred during the first epoch, followed by smaller improvements in subsequent epochs.

The reduction in evaluation loss and perplexity demonstrates improved prediction of held-out domain response tokens. However, these metrics do not independently establish improved factual correctness.

The trained adapter weights (approximately 48 MB) are included in [`adapters/adapter_C/`](adapters/adapter_C/).

Results: `b2_results/` — Training summary, loss log and loss curves.

---

## Part B3 — Baseline vs Fine-Tuned Evaluation

The base model and the fine-tuned model were evaluated using the same three domain prompts with the baseline settings:

* BF16 precision configuration.
* Greedy decoding.
* max_new_tokens=150.
* No system prompt.
* Same model family and tokenizer.

The baseline was rerun on the lab GPU so that inference speed figures could be compared within the same hardware environment.

### Comparative Results

| Metric | Baseline | Fine-Tuned (Adapter C) |
|---|---|---|
| Stop reason | Token limit ×3 | EOS ×3 |
| Generated tokens — Networking | 150 | 135 |
| Generated tokens — Ubuntu NTFS | 150 | 137 |
| Generated tokens — AWS EC2 | 150 | 122 |
| Natural response completion | 0/3 | 3/3 |
| Throughput on lab GPU | Approximately 49 tok/s | Approximately 33 tok/s |
| Manual rubric total | 47/75 | 47/75 |

### Qualitative Observations

Fine-tuning changed how the model answers more than what it knows.

Every adapted answer became a complete, concise numbered procedure. Both factual errors identified in the baseline evaluation disappeared: power cycling described as a factory reset and ntfs-3g described as a kernel module.

Cisco IOS terminology from the corpus also appeared in the adapted responses.

However, the adapter introduced new inaccuracies, including an invalid IOS interface name and an incorrect use of a command in the Ubuntu troubleshooting response. The adapted AWS EC2 response also lost breadth by omitting network ACL checks.

Consequently, the overall manual rubric score remained unchanged at 47/75.

The unmerged LoRA adapter introduced additional inference overhead, with lower measured generation throughput compared with the baseline.

These findings demonstrate that improved evaluation loss, response structure and natural completion do not necessarily translate into improved overall factual accuracy.

Higher-quality training pairs, stronger factual validation and a larger evaluation set would be needed to improve and measure technical coverage.

Results: `b3_results/` — Baseline and adapter outputs in CSV and JSON formats.

---

## Part C — Inference Optimization & Production Metrics

Part C is implemented in `Part_C_Inference_Optimization.ipynb` and `part_c_benchmark.py`.

It reuses the pinned Qwen2.5-3B-Instruct checkpoint and tokenizer, the three prompts in `domain_prompts.json`, and user-only chat formatting.

The experiments were conducted using a CUDA-enabled environment with an NVIDIA Tesla T4 GPU and 15 GB of available GPU memory.

The evaluation focuses on decoding strategies, speculative decoding, quantization, generation latency, inference throughput, GPU memory utilization and estimated production cost.

### Experimental Configuration

| Parameter | Configuration |
|---|---|
| Target model | Qwen/Qwen2.5-3B-Instruct |
| Draft model | Qwen/Qwen2.5-0.5B-Instruct |
| GPU | NVIDIA Tesla T4 |
| Available GPU memory | 15 GB |
| Model-loading precision | BF16 |
| Quantization | 4-bit NF4 |
| NF4 compute dtype | BF16 |
| Native BF16 acceleration | Unavailable |
| Maximum new tokens | 150 |
| Random seed | 42 |
| Selected decoding strategy | Greedy |
| GPU reference hourly rate | ₹3.50 |

The benchmark configures the models to load in BF16 as specified in the assignment. The measured baseline peak GPU memory utilization of 6.194 GB is consistent with the expected footprint of approximately 3.09 billion parameters represented using 16-bit weights.

The Tesla T4 does not provide native BF16 acceleration. Consequently, alternative numerical execution paths may be used by the underlying libraries, potentially influencing measured inference performance.

---

## Part C1 — Decoding Strategies and Sampling

### Methodology

The script generates up to 150 new tokens for each of the three Part A prompts using seven decoding configurations.

| Strategy | Configuration |
|---|---|
| Greedy decoding | Deterministic highest-probability token selection |
| Beam search | 4 beams |
| Top-K sampling | k=50 |
| Top-P sampling | p=0.9 |
| Temperature sampling | temperature=0.2 |
| Temperature sampling | temperature=0.7 |
| Temperature sampling | temperature=1.2 |

Sampling uses a fixed random seed of 42.

The three fixed domain prompts produce a total of 21 generation runs across the seven configurations.

### Measured Throughput

| Domain | Greedy | Beam Search | Top-K | Top-P | Temp 0.2 | Temp 0.7 | Temp 1.2 |
|---|---|---|---|---|---|---|---|
| Networking | 17.43 | 5.94 | 16.99 | 17.59 | 17.56 | 17.29 | 17.58 |
| Ubuntu NTFS | 18.53 | 5.70 | 18.90 | 19.03 | 19.21 | 19.11 | 17.91 |
| AWS EC2 | 17.09 | 5.48 | 17.71 | 17.67 | 17.57 | 17.44 | 17.13 |

All throughput values are expressed in tokens per second.

### Average Throughput Comparison

| Decoding Strategy | Mean Throughput (tokens/s) |
|---|---|
| Greedy | 17.68 |
| Beam Search | 5.71 |
| Top-K | 17.87 |
| Top-P | 18.10 |
| Temperature 0.2 | 18.11 |
| Temperature 0.7 | 17.95 |
| Temperature 1.2 | 17.54 |

The throughput values are recovered from saved benchmark outputs and are subject to rounding.

All 21 generated responses reached the configured 150-token generation limit, indicating that response truncation remains a potential limitation.

### Qualitative Observations

Greedy decoding was selected for consistency and reproducibility rather than superior factual accuracy.

Although temperature 0.2 and Top-P sampling achieved marginally higher throughput, greedy decoding provides deterministic token selection, which is desirable for technical customer support applications.

Qualitative evaluation identified factual limitations across decoding strategies.

For example, greedy decoding incorrectly described ntfs-3g as a kernel module, while temperature 1.2 suggested formatting the NTFS partition. Such recommendations can have significant operational consequences and require technical validation before use.

Beam search introduced substantial computational overhead without establishing a corresponding improvement in response quality.

### Decoding Strategy Selection and Analysis

Greedy decoding was selected because consistent and reproducible responses are important for technical customer support. Its average throughput of 17.68 tokens per second was comparable to Top-P sampling at 18.10 and temperature 0.2 at 18.11 tokens per second. Beam search achieved only 5.71 tokens per second, introducing considerable computational overhead. However, deterministic decoding did not guarantee factual accuracy: the Ubuntu response incorrectly described ntfs-3g as a kernel module, while temperature 1.2 suggested formatting the NTFS partition. All strategies reached the 150-token generation limit. Therefore, greedy decoding provides a practical efficiency and consistency trade-off, but technical validation remains essential.

---

## Part C2 — Speculative Decoding

### Methodology

Speculative decoding was evaluated using the BF16 Qwen2.5-3B-Instruct target model and the smaller Qwen2.5-0.5B-Instruct draft model.

The draft model belongs to the same model family and was selected to reduce the computational cost of proposing candidate tokens while supporting compatible tokenization.

Standard autoregressive generation and speculative decoding were benchmarked using the same three domain-specific prompts.

Both target and draft models must fit in GPU memory simultaneously.

Transformers assisted generation does not support beam search in the current implementation. Therefore, greedy decoding or a compatible sampling strategy is required for speculative inference.

### Benchmark Results

| Domain | Standard Latency (s) | Speculative Latency (s) | Standard Throughput (tok/s) | Speculative Throughput (tok/s) |
|---|---|---|---|---|
| Networking | 8.30 | 18.31 | 18.06 | 8.19 |
| Ubuntu NTFS | 8.44 | 13.54 | 17.78 | 11.08 |
| AWS EC2 | 8.32 | 18.76 | 18.02 | 8.00 |
| Average | 8.35 | 16.87 | 17.96 | 9.09 |

### Throughput Change

| Domain | Throughput Change |
|---|---|
| Networking | −54.64% |
| Ubuntu NTFS | −37.70% |
| AWS EC2 | −55.63% |
| Overall average | Approximately −49% |

### Response Consistency

| Domain | Standard and Speculative Responses Identical |
|---|---|
| Networking | No |
| Ubuntu NTFS | No |
| AWS EC2 | No |

### Detailed Observations

Speculative decoding did not provide the expected inference acceleration on the evaluated hardware.

Standard autoregressive generation achieved an average throughput of approximately 17.96 tokens per second, compared with 9.09 tokens per second for speculative decoding.

Average generation latency increased from approximately 8.35 seconds to 16.87 seconds.

A possible explanation is that the additional draft-model computation and target-model verification overhead exceeded the computational savings obtained from accepting candidate tokens.

The relatively small target model and the absence of native BF16 acceleration on the Tesla T4 may also have influenced the measured performance.

Draft-token acceptance statistics were not available, so the precise cause of the performance degradation could not be established conclusively.

Although greedy speculative decoding is theoretically expected to reproduce standard greedy generation under equivalent numerical conditions, all three generated response pairs differed.

Differences in numerical precision, attention kernels or batched target-model verification may alter token probability rankings during generation. These are plausible explanations rather than experimentally established causes.

No consistent improvement in response quality was established.

Based on the measured results, speculative decoding is not recommended for the evaluated model and hardware configuration.

---

## Part C3 — Quantization and Production Cost

### Quantization Methodology

NormalFloat 4-bit quantization represents model weights using a compact four-bit representation.

NF4 is designed for weight distributions commonly encountered in neural networks and provides substantial reductions in model-weight memory requirements.

The quantization configuration retains BF16 as the requested compute dtype.

| Parameter | Value |
|---|---|
| load_in_4bit | True |
| bnb_4bit_quant_type | nf4 |
| bnb_4bit_compute_dtype | torch.bfloat16 |

### Benchmark Configurations

The selected decoding strategy was benchmarked using ten fixed prompts from `part_c_prompts_10.json`, including the three Part A prompts.

Three inference configurations were evaluated:

1. BF16 unquantized baseline.
2. 4-bit NF4 quantization.
3. 4-bit NF4 quantization combined with speculative decoding.

The experiment measured GPU memory utilization, generated token count, inference throughput and estimated production cost.

### Production Cost Calculation

The assignment-specified Tesla T4 reference rate of ₹3.50 per hour was used for production cost estimation.

`Throughput = Generated tokens / Generation time`

`Cost per million tokens = (1,000,000 / Throughput) × (Hourly GPU rate / 3,600)`

For the Tesla T4:

`Cost per million tokens = 972.2222 / Throughput`

The calculated costs represent estimated GPU generation costs under the assignment’s reference pricing assumptions.

They do not represent actual cloud billing and exclude infrastructure, networking, idle capacity and operational overhead.

### Production Benchmark Results

| Configuration | Peak VRAM (GB) | Throughput (tokens/s) | Cost per 1M Tokens (INR) |
|---|---|---|---|
| BF16 baseline | 6.194 | 18.465 | 52.652 |
| 4-bit NF4 | 2.255 | 13.574 | 71.624 |
| NF4 + Speculative Decoding | 3.293 | 9.729 | 99.932 |

### Comparison Against BF16 Baseline

| Metric | 4-bit NF4 | NF4 + Speculative |
|---|---|---|
| Peak VRAM reduction | 63.59% | 46.84% |
| Throughput reduction | 26.49% | 47.31% |
| Estimated production cost increase | 36.03% | 89.80% |

### Detailed Observations

Standalone NF4 quantization reduced peak GPU memory utilization from 6.194 GB to 2.255 GB, representing a memory saving of approximately 63.59%.

However, the improvement in memory efficiency did not translate into faster inference.

Throughput decreased from 18.465 to 13.574 tokens per second, while the estimated cost per million tokens increased from ₹52.652 to ₹71.624.

Combining NF4 quantization with speculative decoding further reduced throughput to 9.729 tokens per second and increased peak GPU memory consumption to 3.293 GB compared with standalone NF4.

The resulting estimated production cost was ₹99.932 per million tokens.

These results demonstrate that quantization primarily provides memory-efficiency benefits and does not necessarily improve inference throughput or reduce operational cost.

Quantization and dequantization overhead, additional draft-model computation and hardware-specific numerical execution paths may have contributed to the observed performance differences.

The results should not be generalized to GPUs with native BF16 acceleration without additional controlled benchmarking.

### Production Deployment Recommendation

The unquantized BF16 baseline is recommended for the evaluated single-request workload because it achieved the highest measured throughput of 18.465 tokens per second and the lowest estimated generation cost of ₹52.652 per million tokens.

Standalone NF4 quantization is a suitable alternative for memory-constrained deployments where reduced GPU memory utilization is more important than maximum single-request throughput.

Speculative decoding is not recommended for the evaluated model and hardware configuration because it increased generation latency and estimated production cost.

For a production deployment targeting the Tesla T4, FP16 would be a natural alternative to evaluate because the GPU does not provide native BF16 acceleration.

A separate controlled BF16-versus-FP16 benchmark would be required to establish the corresponding performance and quality differences.

### Result Provenance

The checked-in files under `part_c_results/recovered/` were reconstructed from saved notebook and runtime outputs because the original runtime result files were unavailable.

The recovered evidence includes:

* C1 generated responses and rounded throughput measurements. Original per-run latency records were not recovered.
* C2 paired responses and performance measurements.
* C3 aggregate memory, throughput and production cost comparisons.
* One recovered C3 response sample whose original prompt association is unknown.

The recovered C3 sample should not be treated as a complete per-prompt quantization result.

The recovered results are maintained separately to distinguish reconstructed experimental evidence from original raw benchmark outputs.

Recovered files are available under:

```
part_c_results/
└── recovered/
    ├── README.md
    ├── decoding_recovered.csv
    ├── decoding_recovered.jsonl
    ├── speculative_recovered.csv
    ├── speculative_recovered.jsonl
    ├── cost_summary_recovered.csv
    ├── cost_summary_recovered.jsonl
    └── quantization_unmapped_sample.json
```

A fresh execution of the benchmark script generates complete result files:

```
part_c_results/
├── decoding_results.jsonl
├── decoding_results.csv
├── speculative_results.jsonl
├── speculative_results.csv
├── quantization_results.jsonl
├── quantization_results.csv
├── cost_summary.csv
├── cost_summary.md
└── run_metadata.json
```

### Running Part C

Use a CUDA-enabled GPU environment with sufficient CPU RAM, GPU memory and disk storage.

The notebook contains environment configuration, benchmark execution and result comparison sections.

Alternatively, execute the benchmark script directly from the repository root.

The --allow-download option permits downloading the target or draft model checkpoint if it is not already cached.

### C1 — Decoding Strategies

```bash
python3 part_c_benchmark.py \
    --stage decoding \
    --hourly-rate 3.5 \
    --allow-download
```

Review the generated responses and select a suitable decoding strategy before executing the remaining experiments.

### C2 — Speculative Decoding

```bash
python3 part_c_benchmark.py \
    --stage speculative \
    --best-strategy greedy \
    --hourly-rate 3.5 \
    --allow-download
```

### C3 — Quantization and Production Cost

```bash
python3 part_c_benchmark.py \
    --stage quantization \
    --best-strategy greedy \
    --hourly-rate 3.5 \
    --allow-download
```

The hourly rate of ₹3.50 corresponds to the assignment’s Tesla T4 reference pricing. For other GPU configurations, use the applicable assignment-specified hourly rate.

Execute C1 first and select the decoding strategy based on measured performance and qualitative response analysis before proceeding with C2 and C3.

Export the executed notebook with visible outputs using:

```bash
jupyter nbconvert --to html Part_C_Inference_Optimization.ipynb
```

---

## Experimental Environment

Different hardware environments were used across the assignment stages.

| Component | Part A | Parts B1–B3 | Part C |
|---|---|---|---|
| Hardware | Apple MacBook Air M4 | NVIDIA RTX PRO 6000 Blackwell | NVIDIA Tesla T4 |
| Available memory | 16 GB unified memory | 96 GB VRAM | 15 GB VRAM |
| Acceleration | Apple MPS | NVIDIA CUDA | NVIDIA CUDA |
| Model | Qwen2.5-3B-Instruct | Qwen2.5-3B-Instruct | Qwen2.5-3B-Instruct |
| Precision configuration | BF16 | NF4 with BF16 compute | BF16 and NF4 |

Parts B1–B3 were executed in the BITS Prayogshala remote lab using Kubeflow.

Part C inference optimization experiments used a CUDA-enabled environment with an NVIDIA Tesla T4 GPU.

### Software Configuration

| Component | Parts B1–B3 | Part C |
|---|---|---|
| PyTorch | 2.15.0 | 2.14.1+cu130 |
| CUDA | 13.2 | 13.0 |
| Transformers | 5.26.0 | 5.26.0 |
| PEFT | 0.22.0 | Not independently recorded |
| BitsAndBytes | 0.50.2 | 0.50.2 |
| Native BF16 support | Available | Unavailable |

The Part C software versions reflect the recorded environment and dependency configuration available in the project documentation.

The Part C benchmark retains BF16 model-loading settings and uses use_kernels=False.

The absence of native BF16 acceleration on the Tesla T4 is documented as a hardware limitation when interpreting measured inference performance.

Performance measurements obtained from different hardware environments should not be directly compared to establish optimization speedups.

See `requirements.txt` for dependency configuration.

---

## Technical Challenges and Resolutions

Several infrastructure and software compatibility challenges were encountered during the assignment.

| Challenge | Resolution |
|---|---|
| GPU resource scheduling restrictions | Revised resource allocation and selected an available CUDA-enabled execution environment |
| Limited container CPU RAM | Identified container memory limits using Kubernetes cgroup statistics |
| Insufficient persistent disk space | Redirected model downloads and package caches to storage with sufficient capacity |
| Python dependency conflicts | Used compatible package configurations and isolated environments during earlier execution attempts |
| Temporary environment resets | Recreated dependencies and retained assignment artifacts separately |
| Incorrect Jupyter kernel selection | Verified the active Python interpreter and execution environment |
| Transformers API compatibility | Aligned model-loading parameters with the installed Transformers version |
| BitsAndBytes CUDA compatibility | Selected compatible quantization dependencies and verified GPU quantization functionality |
| Missing original runtime outputs | Recovered available experimental evidence from saved notebook outputs |
| GPU-specific production pricing | Recalculated estimated costs using the Tesla T4 reference rate of ₹3.50/hour |

These challenges highlight the importance of environment reproducibility, resource monitoring, dependency compatibility and persistent benchmark artifact storage when developing production-oriented LLM applications.

---

## Limitations

* The domain corpus is restricted to eleven technical documents.
* Instruction dataset coverage is imbalanced toward AWS EC2 troubleshooting.
* Lexical groundedness filtering does not guarantee factual correctness.
* Synthetic instruction generation can introduce inaccurate or incomplete responses.
* Only three prompts were used for baseline and fine-tuned model evaluation.
* Only one QLoRA adapter configuration was trained.
* The manual evaluation score remained unchanged after fine-tuning.
* All C1 responses reached the configured 150-token generation limit.
* The Tesla T4 does not provide native BF16 acceleration.
* Draft-token acceptance statistics were unavailable for speculative decoding.
* Original raw Part C runtime outputs were not fully retained; recovered evidence is documented separately.
* Complete per-prompt C3 outputs and original execution metadata are unavailable.
* Production cost estimates exclude additional infrastructure and operational overhead.
* Performance results are specific to the evaluated models, prompts, numerical configuration and hardware.

---

## Future Enhancements

Potential improvements include:

* Expanding the technical documentation corpus.
* Improving dataset balance across troubleshooting domains.
* Introducing expert-reviewed instruction datasets.
* Implementing semantic and factual groundedness validation.
* Evaluating larger and more diverse prompt sets.
* Comparing multiple QLoRA adapter configurations.
* Evaluating merged LoRA adapters.
* Integrating Retrieval-Augmented Generation for current technical documentation.
* Validating generated commands and configuration recommendations.
* Comparing BF16 and FP16 inference on T4 hardware.
* Repeating production benchmarks on GPUs with native BF16 acceleration.
* Recording draft-token acceptance statistics.
* Evaluating concurrent and batched inference workloads.
* Combining QLoRA adaptation with NF4 quantization and speculative decoding.
* Persisting benchmark results incrementally to improve reproducibility.

---

## Conclusion

This assignment demonstrates an end-to-end approach to developing a domain-specific troubleshooting assistant using a pretrained large language model.

A technical corpus containing eleven official documentation sources was constructed and validated. The preprocessing pipeline retained 3,607 technical chunks with a retention rate of 98.39%.

A supervised instruction dataset containing 708 accepted instruction–response pairs was generated and used to fine-tune Qwen2.5-3B-Instruct through QLoRA.

The high-capacity adapter updated approximately 0.39% of the model parameters while achieving a 34.95% reduction in evaluation loss and a 57.04% reduction in perplexity.

Fine-tuning improved response structure, domain terminology and natural response completion. However, the unchanged manual evaluation score demonstrates that improved language modeling metrics do not necessarily guarantee improved factual accuracy.

The production optimization experiments established that greedy decoding provides a practical balance between deterministic generation and inference efficiency.

Speculative decoding did not improve throughput on the evaluated Tesla T4 hardware. Standalone NF4 quantization achieved a substantial GPU memory reduction of approximately 63.59%, but introduced a throughput and estimated production cost trade-off.

The unquantized BF16 baseline achieved the highest measured throughput of 18.465 tokens per second and the lowest estimated generation cost of ₹52.652 per million tokens.

Standalone NF4 remains a suitable alternative for memory-constrained deployment scenarios.

Overall, the experimental findings demonstrate that effective enterprise LLM deployment requires balancing domain adaptation, factual reliability, generation consistency, computational efficiency, hardware compatibility and production economics rather than optimizing any single metric in isolation.

---

## Repository Structure

| Path | Contents |
|---|---|
| `Reference_Docs/` | Source technical PDFs |
| `domain_corpus/` | Original extracted text files generated by `pdf_to_txt.py` |
| `cleaned_corpus/` | Cleaned corpus generated by `clean_corpus.py`, including `cleaned_chunks.json` |
| `notebooks/` | Part A notebook and HTML export |
| `baseline_results/` | Baseline outputs and architecture reports for 150-token and 512-token experiments |
| `verification/` | Corpus validation, statistics, extraction metadata and coverage reports |
| `instruction_dataset.jsonl` | Final instruction–response dataset |
| `instruction_data/` | Training/evaluation split, generation prompt and supporting dataset files |
| `build_instruction_dataset.py` | Synthetic instruction dataset generation implementation |
| `b2_results/` | QLoRA training results and loss curves |
| `b3_results/` | Baseline and fine-tuned model evaluation outputs |
| `Part_B1_Instruction_Dataset.ipynb` | Executed Part B1 notebook |
| `Part_B1_Instruction_Dataset.html` | Part B1 HTML export |
| `Part_B2_B3_QLoRA_FineTuning.ipynb` | Executed Part B2/B3 notebook |
| `Part_B2_B3_QLoRA_FineTuning.html` | Part B2/B3 HTML export |
| `part_c_benchmark.py` | Part C benchmark implementation |
| `part_c_prompts_10.json` | Fixed ten-prompt production benchmark dataset |
| `Part_C_Inference_Optimization.ipynb` | Part C benchmark notebook |
| `Part_C_Inference_Optimization.html` | Part C HTML export |
| `adapters/adapter_C/` | Trained QLoRA Adapter C weights |
| `part_c_results/recovered/` | Recovered Part C experimental evidence |
| `domain_prompts.json` | Three fixed domain evaluation prompts |
| [`Group160_Assignment1B_Report.pdf`](Group160_Assignment1B_Report.pdf) | Final assignment report |
| `requirements.txt` | Python dependency configuration |
| `README.md` | Project documentation |

## References

1. BITS Pilani — Assignment 1: Domain LLM Adaptation & Production Optimization.
2. Qwen2.5-3B-Instruct.
3. Qwen2.5-0.5B-Instruct.
4. QLoRA: Efficient Finetuning of Quantized LLMs.
5. Fast Inference from Transformers via Speculative Decoding.
6. Hugging Face Transformers.
7. Hugging Face PEFT.
8. BitsAndBytes Documentation.
9. Cisco Technical Support Documentation.
10. Ubuntu Server Documentation.
11. AWS Documentation.
12. Microsoft Learn.
