Variant 2 — Troubleshooting Assistant for Customer Support

Assignment 1B — Domain LLM Adaptation & Production Optimization

Birla Institute of Technology and Science, Pilani

M.Tech — Artificial Intelligence and Machine Learning

Academic Year: 2026–2027

Group Number: 160

Group Member	Student ID
Aparna G	2025aa05690
Akesh John Koshy	2025ab05181
Sandya B K	2025aa05827
Utsav Lakshkar	2025aa05700

Assignment Report: Report.pdf

Project Overview

This project presents an end-to-end pipeline for developing a domain-adapted troubleshooting assistant using Qwen2.5-3B-Instruct.

General-purpose Large Language Models (LLMs) can generate technically inaccurate, incomplete or insufficiently domain-specific troubleshooting recommendations. Domain adaptation and inference optimization are therefore essential for developing reliable and computationally efficient enterprise assistants.

The project investigates domain-specific corpus preparation, synthetic instruction dataset generation, parameter-efficient fine-tuning using QLoRA, decoding strategies, speculative decoding, NF4 quantization and production cost estimation.

Completing this pipeline — from domain PDFs to a fine-tuned, quantized and production-benchmarked domain LLM — provides hands-on experience with the adaptation and serving workflows used by AI engineering teams building real-world LLM products.

Progress Overview

Part	Component	Marks	Status	Notebook
A1	Domain data collection & cleaning	1	Complete	Part A (HTML)
A2	Baseline model output	1	Complete	Part A
B1	Instruction dataset creation	2	Complete	Part B1 (HTML)
B2	QLoRA fine-tuning — Adapter C	2	Complete	Part B2/B3 (HTML)
B3	Baseline vs adapter evaluation	1	Complete	Part B2/B3
C1	Decoding strategies and sampling	3	Benchmarked	Part C
C2	Speculative decoding	2	Benchmarked	Part C
C3	Quantization and production cost	3	Benchmarked	Part C
Total		15		

Key Experimental Findings

Metric	Result
Source technical documents	11
Initial corpus chunks	3,666
Retained corpus chunks	3,607
Corpus retention rate	98.39%
Automated corpus validation checks	20 passed
Accepted instruction–response pairs	708
Training / evaluation split	566 / 142
Trainable parameters	12.09M
Percentage of trainable parameters	0.39%
Evaluation loss reduction	34.95%
Perplexity reduction	57.04%
Natural response completion after fine-tuning	3/3
Part C benchmark generations	57
Selected decoding strategy	Greedy
Highest production benchmark throughput	18.465 tokens/s
NF4 peak VRAM reduction	63.59%
Lowest estimated cost per million tokens	₹52.652

End-to-End Architecture

Part A — Domain Data Preparation
Technical PDF Documents
        ↓
Text Extraction
        ↓
Text Normalization and Cleaning
        ↓
Paragraph-Based Chunking
        ↓
Length Filtering
        ↓
Deduplication
        ↓
Language Filtering
        ↓
Validated Domain Corpus
        ↓
Baseline Model Evaluation
Part B — Domain Adaptation
Cleaned Domain Corpus
        ↓
Synthetic Instruction Generation
        ↓
Groundedness and Quality Filtering
        ↓
Instruction Dataset
        ↓
80:20 Training and Evaluation Split
        ↓
4-bit NF4 Base Model
        ↓
QLoRA Fine-Tuning — Adapter C
        ↓
Baseline vs Fine-Tuned Evaluation
Part C — Production Optimization
Qwen2.5-3B-Instruct Base Model
        ↓
Decoding Strategy Evaluation
        ↓
Speculative Decoding
        ↓
4-bit NF4 Quantization
        ↓
Latency, Throughput and VRAM Measurement
        ↓
Production Cost Estimation
        ↓
Deployment Recommendation

⸻

Part A1 — Domain Data Collection and Cleaning

Domain Selection

The selected enterprise domain is IT troubleshooting and customer support.

Technical troubleshooting requires accurate diagnostic reasoning, appropriate command usage, structured instructions and reliable recommendations.

The corpus covers network connectivity, router troubleshooting, Ubuntu filesystem issues, AWS cloud infrastructure, EC2 connectivity, Windows networking and Microsoft enterprise services.

Corpus Creation Using PDFs

Eleven technical documents were collected from official documentation sources.

Sr. No.	Organisation	Description	Source
1	Cisco	TCP/IP Troubleshooting	Cisco TCP/IP Support
2	Cisco	Router Interface Troubleshooting	Router Interface Issues
3	Ubuntu	Ubuntu Server Documentation	Ubuntu Server Guide
4	Ubuntu	About Debuginfod	Ubuntu Debuginfod Documentation
5	Ubuntu	NTFS Error Recovery — ntfsfix	ntfsfix
6	Ubuntu	NTFS Read/Write Driver — ntfs-3g	ntfs-3g
7	AWS	AWS Support User Guide	AWS Support Guide
8	AWS	Amazon EC2 User Guide	EC2 Troubleshooting
9	Microsoft	Windows Wi-Fi Troubleshooting	Windows Wi-Fi Support
10	Microsoft	Azure Virtual Machine RDP Troubleshooting	Azure RDP Troubleshooting
11	Microsoft	Microsoft 365 Service Health	Microsoft 365 Service Health

The corpus exceeds the assignment requirement of five source documents.

Corpus Cleaning and Validation

The extracted text underwent Unicode normalization, noise removal, paragraph-based chunking, minimum-length filtering, corpus-wide exact deduplication, within-document near-duplicate detection using TF-IDF and cosine similarity, and automated language filtering.

Length Filtering

A retrospective document-level minimum threshold of 1,000 bytes was applied to identify empty or unusually short extracted documents.

All eleven documents satisfied this threshold.

At the chunk level, a minimum length of 50 words was used to remove sections containing insufficient technical information.

Very short fragments may contain headings, navigation elements or incomplete procedures. Removing such fragments improves the suitability of the corpus for instruction generation.

Deduplication

Exact duplicate detection was performed across the corpus.

Near-duplicate detection was performed using TF-IDF representations and cosine similarity within documents.

Manual review identified cases where highly similar technical passages contained different commands or configuration details.

Fourteen technically useful chunks were protected from near-duplicate rejection using a predefined exclusion list.

Language Filtering

Automated language filtering was applied at the chunk level to retain English-language technical content.

Thirty-three chunks were excluded by the language filter.

Technical commands, configuration identifiers and tabular content may cause false-positive language classifications. Automated language filtering therefore has limitations when applied to technical documentation.

The source documents were selected from official English-language documentation. A separate automated whole-document language classification was not performed.

Document-Level Retention

Document-Level Measure	Before	After
Source PDFs / extracted TXT files	11	11
Documents retained after length screening	11	11
Documents represented in the cleaned corpus	11	11

No entire document was removed. Filtering primarily operates on chunks within documents to preserve useful technical sections.

Corpus Statistics

Metric	Value
Source documents	11
Extracted text files	11
Retained documents	11
Initial chunks	3,666
Retained chunks	3,607
Rejected chunks	59
Chunk retention rate	98.39%
Original word count	1,388,256
Cleaned word count	1,355,942
Word count reduction	2.33%
Protected technical chunks	14
Language-rejected chunks	33
Automated validation checks	20
Validation failures	0

Corpus Cleaning Inference

The preprocessing pipeline retained 98.39% of the original chunks, indicating that most extracted content was suitable for domain adaptation.

The word count decreased by 32,314 words, representing a reduction of approximately 2.33%.

Language filtering accounted for 33 of the 59 rejected chunks, making it the largest rejection category.

The relatively high retention rate is consistent with the use of official technical documentation rather than unstructured web content.

Manual review of near-duplicate chunks was particularly valuable because small differences in technical commands can represent substantially different troubleshooting procedures.

All twenty automated validation checks passed, providing evidence of structural consistency and preprocessing integrity.

Corpus Coverage Verification

The initial corpus was manually evaluated against the three selected domain evaluation topics.

Domain	Initial Coverage	Final Coverage
Networking	Moderate	Moderate
Ubuntu NTFS	Insufficient	Strong
AWS EC2	Strong	Strong

The initial Ubuntu corpus did not adequately cover NTFS-specific troubleshooting.

Two additional official Ubuntu documents, ntfsfix and ntfs-3g, were incorporated to address this gap.

The corpus expanded from nine to eleven documents, while the retained chunk count increased from 3,599 to 3,607.

Corpus size alone does not guarantee adequate domain coverage. Targeted inclusion of relevant technical documents is more valuable than indiscriminately increasing training data volume.

Detailed findings are available in the Corpus Coverage Report and Baseline Evaluation Report.

⸻

Part A2 — Baseline Model Evaluation

Model Selection

Qwen2.5-3B-Instruct was selected as the base model because it provides a practical balance between model capacity, computational requirements and instruction-following capabilities.

Model Architecture

Architecture Parameter	Value
Model	Qwen/Qwen2.5-3B-Instruct
Architecture	Decoder-only Transformer
Total parameters	Approximately 3.086 billion
Decoder layers	36
Hidden size	2,048
Vocabulary size	151,936
Baseline precision	BF16

Baseline Configuration

Parameter	Configuration
Decoding strategy	Greedy
Sampling	Disabled
Maximum new tokens	150
System prompt	None
Quantization	None
Fine-tuning	None

Three domain-specific prompts covering networking, Ubuntu NTFS and AWS EC2 connectivity were evaluated.

The exact prompts are maintained in domain_prompts.json and reused throughout the assignment.

Baseline inference was performed on an Apple MacBook Air M4 with 16 GB unified memory using PyTorch, Hugging Face Transformers and Apple MPS acceleration.

Initial Baseline Results

Domain	Generated Tokens	Latency (s)	Throughput (tokens/s)
Networking	150	10.0615	14.9084
Ubuntu NTFS	150	9.6465	15.5496
AWS EC2	150	9.6052	15.6165
Overall	450	9.77 average	15.35

Baseline Observations

Networking: The baseline model generated relevant troubleshooting instructions but incorrectly associated power cycling with factory resetting. Such inaccuracies are significant because factory resetting a device may result in configuration loss.

Ubuntu NTFS: The baseline response incorrectly described the ntfs-3g userspace filesystem driver as a kernel module.

AWS EC2: The model correctly identified security groups and network access control lists as relevant connectivity troubleshooting components.

All three responses reached the configured 150-token generation limit. Therefore, response incompleteness cannot be attributed solely to limitations in the model’s domain knowledge.

Extended Baseline Evaluation

An additional experiment increased the maximum generation limit from 150 to 512 tokens while retaining the same model, prompts, BF16 precision and greedy decoding strategy.

Domain	Generated Tokens	Latency (s)	Throughput (tokens/s)
Networking	512	34.7038	14.7534
Ubuntu NTFS	512	34.0110	15.0539
AWS EC2	512	33.7456	15.1724
Overall	1,536	34.15 average	14.99

Increasing the generation limit improved response coverage but did not consistently improve factual accuracy.

Throughput remained relatively stable, while total generation latency increased substantially.

All responses reached the configured token limit in both experiments.

These observations demonstrate that longer responses do not necessarily produce more reliable troubleshooting instructions and motivate the use of domain-specific adaptation.

Results: baseline_results/.

⸻

Part B1 — Instruction Dataset Creation

Dataset Generation Methodology

The cleaned corpus was transformed into a supervised instruction dataset using synthetic generation with Qwen2.5-3B-Instruct.

The same model family and tokenizer were retained throughout the assignment.

A total of 426 source chunks were selected for instruction generation.

Because the AWS EC2 documentation represented a substantial portion of the corpus, document-aware sampling was used to improve representation of smaller technical documents.

Three instruction–response pairs were requested per selected chunk.

The exact synthetic generation prompt is preserved in instruction_data/generation_prompt.txt.

Dataset Format

The final dataset is stored in JSONL format.

Each record contains:

* instruction: A technical troubleshooting question.
* response: An answer intended to be grounded in the corresponding source material.

The final dataset is available in instruction_dataset.jsonl.

Quality Filtering

Filter	Rule	Rejected
Groundedness	Minimum 60% content-word overlap with source	304
Response length	Between 12 and 300 words	78
Meta-references	Remove references to the supplied excerpt	9
Near-duplicate instructions	TF-IDF cosine similarity ≥ 0.85	4
Exact duplicates	Identical normalized instructions	1
Evaluation leakage	Similarity ≥ 0.50 to evaluation prompts	0
Invalid JSON	Unparseable generated chunks	3 chunks

Dataset Statistics

Metric	Value
Selected source chunks	426
Raw generated pairs	1,104
Accepted pairs	708
Rejected pairs	396
Acceptance rate	64.1%
Training examples	566
Evaluation examples	142
Training proportion	Approximately 80%
Evaluation proportion	Approximately 20%
Random seed	42
Average tokens per example	128.6
Maximum tokens per example	403
Source document coverage	11 of 11

Evaluation Topic Representation

Domain	Supporting Instruction Pairs
Networking	44
Ubuntu NTFS	12
AWS EC2	303

Dataset Size Justification

The dataset contains 708 accepted examples, providing a manageable supervised fine-tuning workload for a three-billion-parameter model.

The average sequence length of 128.6 tokens is substantially below the configured maximum training sequence length of 512 tokens.

The dataset therefore supports efficient training while preserving sufficient space for longer troubleshooting procedures.

Detailed Inference

The groundedness filter rejected the largest number of instruction pairs, demonstrating that synthetic instruction generation can produce responses that are insufficiently supported by source documentation.

The final acceptance rate of 64.1% indicates the importance of automated quality filtering.

However, lexical overlap is not equivalent to factual correctness. A response may contain source terminology while presenting incorrect reasoning.

The distribution of evaluation-topic examples also indicates an imbalance toward AWS EC2 troubleshooting.

Improved document balancing and expert validation could strengthen future versions of the dataset.

Supporting files:

* build_instruction_dataset.py
* instruction_dataset.jsonl
* instruction_data/
* Part_B1_Instruction_Dataset.ipynb

⸻

Part B2 — QLoRA Instruction Fine-Tuning

Methodology

Quantized Low-Rank Adaptation enables efficient fine-tuning by loading the base model in a low-precision representation and training a comparatively small number of additional adapter parameters.

The original model weights remain frozen while low-rank matrices learn task-specific adaptations.

The implementation uses 4-bit NormalFloat quantization with BF16 computation.

Adapter Selection

Adapter C, the high-capacity configuration, was selected.

Parameter	Value
LoRA rank	32
LoRA alpha	32
LoRA dropout	0.05
Target modules	q_proj, v_proj, o_proj
Trainable parameters	12.09 million
Trainable parameter percentage	0.39%

Technical troubleshooting requires domain terminology, diagnostic reasoning and structured procedural responses.

Adapter C provides greater adaptation capacity than the lower-rank alternatives while still updating only a small proportion of the model parameters.

Only one adapter configuration was trained. Therefore, superiority over Adapters A and B was not experimentally established.

Training Hyperparameters

Hyperparameter	Value
Training examples	566
Evaluation examples	142
Batch size	16
Learning rate	0.0002
Number of epochs	3
Maximum sequence length	512
Learning rate scheduler	Cosine
Warm-up steps	5
Optimizer	Paged AdamW 8-bit
Quantization	4-bit NF4
Double quantization	Enabled
Compute precision	BF16
Loss calculation	Response tokens only
Training duration	Approximately 44 seconds

Training Results

Metric	Before Fine-Tuning	After Fine-Tuning	Improvement
Evaluation loss	2.4175	1.5726	34.95%
Perplexity	11.22	4.82	57.04%

Epoch-Wise Evaluation Loss

Epoch	Evaluation Loss
Before training	2.4175
Epoch 1	1.615
Epoch 2	1.580
Epoch 3	1.573

Detailed Inference

Evaluation loss decreased consistently across the three training epochs.

The reduction from 2.4175 to 1.5726 indicates that the adapted model became better at predicting held-out domain response tokens.

Perplexity decreased by approximately 57%, demonstrating improved modeling of the evaluation dataset.

The majority of the loss reduction occurred during the first epoch, followed by smaller improvements in subsequent epochs.

The observed evaluation loss did not increase during training, providing no evidence of overfitting within the three measured epochs.

However, improved evaluation loss does not necessarily establish improved factual correctness. Qualitative evaluation remains essential.

Results: b2_results/.

⸻

Part B3 — Baseline vs Fine-Tuned Model Evaluation

Evaluation Methodology

The baseline and fine-tuned models were evaluated using the same three domain prompts.

The evaluation retained the same base model family, tokenizer, greedy decoding strategy, maximum generation limit of 150 tokens and user-only prompt formatting without a system prompt.

The baseline was rerun on the Part B lab GPU to support a meaningful throughput comparison.

Comparative Results

Metric	Baseline	Fine-Tuned Model
Networking generated tokens	150	135
Ubuntu generated tokens	150	137
AWS EC2 generated tokens	150	122
Natural response completion	0/3	3/3
Throughput	Approximately 49 tokens/s	Approximately 33 tokens/s
Manual evaluation score	47/75	47/75

Qualitative Comparison

Evaluation Dimension	Baseline	Fine-Tuned Model
Response structure	General troubleshooting instructions	More concise numbered procedures
Response termination	Reached token limit	Natural end-of-sequence completion
Domain terminology	General terminology	Increased use of domain terminology
Networking accuracy	Incorrect power-cycle interpretation	Corrected original error but introduced an invalid interface name
Ubuntu accuracy	Incorrect ntfs-3g description	Corrected original error and provided mounting and verification commands, but repeated installation advice and omitted diagnostic steps
AWS EC2 coverage	Included network ACL checks	Omitted network ACL checks
Overall rubric score	47/75	47/75

Detailed Inference

The fine-tuned model demonstrated improvements in response organization and natural completion.

All three adapted responses terminated before reaching the maximum generation limit, whereas all baseline responses reached the limit.

The original factual errors concerning power cycling and ntfs-3g were corrected.

However, the adapted model introduced new technical inaccuracies and reduced the breadth of the AWS EC2 response.

The unchanged manual evaluation score demonstrates that improved language modeling metrics and response presentation do not necessarily translate into improved overall factual accuracy.

The unmerged LoRA adapter also introduced additional inference overhead, reducing measured generation throughput.

Future improvements should focus on higher-quality instruction examples, stronger factual validation and a larger evaluation dataset.

Results: b3_results/.

⸻

Part C — Inference Optimization and Production Metrics

Part C evaluates the computational and qualitative trade-offs associated with different inference configurations.

The same Qwen2.5-3B-Instruct base model is retained throughout the mandatory experiments.

The experiments were conducted in a CUDA-enabled GPU environment using an NVIDIA Tesla T4 with 15 GiB of available VRAM.

The implementation is available in:

* Part_C_Inference_Optimization.ipynb
* part_c_benchmark.py
* part_c_prompts_10.json

Experimental Configuration

Parameter	Value
Target model	Qwen/Qwen2.5-3B-Instruct
Draft model	Qwen/Qwen2.5-0.5B-Instruct
GPU	NVIDIA Tesla T4
Available VRAM	15 GiB
Model-loading dtype	torch.bfloat16
NF4 compute dtype	torch.bfloat16
Native BF16 support	Unavailable
Maximum new tokens	150
Random seed	42
Selected decoding strategy	Greedy
GPU reference hourly rate	₹3.50
Total benchmark generations	57

Models were configured to load in BF16 as specified in the assignment.

The measured baseline peak VRAM of approximately 6.19 GB is consistent with 16-bit model weights.

The Tesla T4 does not provide native BF16 acceleration. BF16 computation therefore depends on alternative execution paths provided by the underlying libraries, which may influence absolute throughput.

FP16 would be a natural alternative to evaluate for a production deployment targeting T4 hardware.

Performance comparisons are restricted to the completed T4 experiments. Measurements from Parts A and B on different hardware are not used to calculate Part C speedups.

⸻

Part C1 — Decoding Strategies and Sampling

Experimental Methodology

Seven decoding configurations were evaluated using the same three domain prompts.

Strategy	Configuration
Greedy	Highest-probability token selection
Beam search	4 beams
Top-K sampling	k=50
Top-P sampling	p=0.9
Temperature sampling	temperature=0.2
Temperature sampling	temperature=0.7
Temperature sampling	temperature=1.2

The maximum number of generated tokens was fixed at 150.

A total of 21 generation runs were completed.

The experiment recorded generated responses, generated token counts, latency and tokens per second.

Decoding Strategy Comparison

Throughput in tokens per second:

Prompt	Greedy	Beam (4)	Top-K	Top-P	T 0.2	T 0.7	T 1.2
Networking	17.43	5.94	16.99	17.59	17.56	17.29	17.58
Ubuntu NTFS	18.53	5.70	18.90	19.03	19.21	19.11	17.91
AWS EC2	17.09	5.48	17.71	17.67	17.57	17.44	17.13

Performance and Quality Comparison

Strategy	Average Latency (s)	Average Throughput (tokens/s)	Quality Observations
Greedy	8.49	17.68	Deterministic; strong EC2 answer; repeats ntfs-3g kernel-module error
Beam search (4)	26.30	5.71	Correctly treats ntfs-3g as a package; substantially slower
Top-K (50)	8.41	17.87	Mostly correct; confused disk tooling on NTFS
Top-P (0.9)	8.30	18.10	Mostly correct; separates power cycling from resetting
Temperature 0.2	8.30	18.11	Similar to greedy; incorrectly associates NACLs with an ENI
Temperature 0.7	8.38	17.94	Varied and mostly correct; recommends an early factory reset
Temperature 1.2	8.56	17.54	Unsafe formatting recommendation and invented tools or rules

Per-Prompt Qualitative Findings

P1 — Router Troubleshooting

Greedy, temperature 0.2 and temperature 0.7 recommend a factory reset early in the troubleshooting procedure.

Top-K and Top-P correctly describe power cycling and distinguish it from factory resetting.

Beam search provides sensible physical connectivity and firmware checks.

Temperature 1.2 introduces an unsupported tool named NetClouds.

None of the seven strategies adequately investigated the recurring 30-minute connectivity pattern, such as a potential DHCP lease-renewal issue.

P2 — Ubuntu NTFS Troubleshooting

Greedy and temperature 0.2 repeat the Part A error of incorrectly describing ntfs-3g as a kernel module.

Beam search correctly treats ntfs-3g as a software package and recommends package verification and installation.

Top-P and temperature 0.7 include partition inspection using lsblk or fdisk -l.

Temperature 1.2 recommends mkfs.ntfs, which would format the filesystem and could destroy existing data. This is an unsafe recommendation for recovering access to an existing partition.

P3 — AWS EC2 Connectivity

Greedy, Top-P and temperature 0.7 cover security-group inbound rules and network ACLs.

Beam search provides detailed console instructions but does not reach network ACL checks within the 150-token budget.

Temperature 0.2 incorrectly associates network ACLs with an elastic network interface, whereas network ACLs are associated with subnets.

Temperature 1.2 introduces unsupported rule terminology.

Detailed Analysis and Strategy Selection

Greedy decoding is recommended for the measured workload because it provides deterministic generation and competitive throughput of 17.68 tokens per second. Its AWS EC2 response covered security-group source IPs and network ACLs within the generation budget. However, greedy decoding incorrectly described ntfs-3g as a kernel module and recommended an early router factory reset. Similar errors occurred at temperature 0.2, suggesting limitations in the base model’s knowledge. Beam search avoided the NTFS terminology error but achieved only 5.71 tokens per second. Temperature 1.2 introduced unsafe formatting advice and invented terminology. Greedy therefore provides a practical efficiency and consistency trade-off, subject to technical validation.

All 21 responses reached the configured 150-token limit, so completeness was assessed within that budget.

The recurrence of the NTFS error across decoding configurations suggests that changing the decoding strategy alone cannot reliably correct knowledge limitations.

Part B3 demonstrated that fine-tuning can remove this particular error, although the adapted model introduced other inaccuracies.

All sampling strategies achieved broadly comparable throughput to greedy decoding. Beam search was materially slower because it maintained four candidate sequences.

⸻

Part C2 — Speculative Decoding

Methodology

Autoregressive language models generate tokens sequentially, which can limit inference throughput.

Speculative decoding introduces a smaller draft model that proposes candidate tokens. The larger target model verifies these candidates and accepts or corrects them.

The technique aims to reduce the number of expensive sequential target-model generation operations.

Model Selection

Component	Configuration
Target model	Qwen2.5-3B-Instruct
Draft model	Qwen2.5-0.5B-Instruct
GPU	NVIDIA Tesla T4
Available VRAM	15 GiB
Target precision	BF16
Decoding strategy	Greedy
Evaluation prompts	3

Qwen2.5-0.5B-Instruct was selected because it is substantially smaller than the target model and belongs to the same model family.

The draft-assisted runs completed successfully, and both models fitted in the available GPU memory simultaneously.

Speculative Decoding Workflow

Input Prompt
      ↓
Draft Model Generates Candidate Tokens
      ↓
Target Model Verifies Candidate Tokens
      ↓
Accepted Tokens Retained
      ↓
Rejected Tokens Corrected
      ↓
Generation Continues
      ↓
Final Response

Performance Metrics

Speedup = Speculative throughput / Standard throughput
Latency reduction (%) =
    (Standard latency - Speculative latency)
    / Standard latency × 100

Benchmark Results

Prompt	Standard Latency (s)	Speculative Latency (s)	Standard Throughput (tok/s)	Speculative Throughput (tok/s)	Speedup
Networking	8.304	18.308	18.063	8.193	0.454×
Ubuntu NTFS	8.437	13.542	17.779	11.077	0.623×
AWS EC2	8.323	18.759	18.023	7.996	0.444×
Average	8.35	16.87	17.96	9.09	Approximately 0.51×

Response Quality and Consistency

Standard and speculative greedy responses were not identical for any of the three prompts.

Prompt	Response Comparison
Networking	Assisted generation prioritizes firmware updates and resetting, whereas plain greedy begins with hardware checks
Ubuntu NTFS	Both responses retain the same incorrect kernel-module description of ntfs-3g
AWS EC2	Assisted generation introduces an incorrect relationship between security groups and network ACLs; plain greedy correctly refers to the subnet

Detailed Inference

Mean throughput decreased from 17.96 to 9.09 tokens per second, representing approximately a 49.4% reduction.

Mean latency increased from 8.35 to 16.87 seconds.

Speculative decoding was slower for every evaluated prompt.

With a 3B target and a 0.5B draft, drafting and verification overhead may have outweighed the savings from accepted tokens on the measured single-request workload.

Draft-token acceptance statistics were not recorded, so this explanation was not directly measured.

Although greedy speculative decoding is theoretically expected to reproduce the target model’s output under equivalent numerical conditions, the observed response pairs were not identical.

The divergences are consistent with small numerical differences during batched target-model verification. The absence of native BF16 acceleration on the Tesla T4 may also have influenced token selection. This cause was not isolated experimentally.

Given the lower throughput and absence of a consistent quality improvement, speculative decoding is not recommended for the measured single-request workload on this hardware.

⸻

Part C3 — 4-bit Quantization and Production Cost

NF4 Quantization

NormalFloat 4-bit quantization represents model weights using a compact four-bit representation.

NF4 is designed for weight distributions commonly encountered in neural networks.

The quantization configuration stores quantized weights in four bits while retaining BF16 as the requested compute dtype.

Quantization Configuration

Parameter	Value
load_in_4bit	True
bnb_4bit_quant_type	nf4
bnb_4bit_compute_dtype	torch.bfloat16
GPU	NVIDIA Tesla T4

Benchmark Configurations

Configuration	Description
BF16 baseline	Original unquantized base model
4-bit NF4	Quantized base model
4-bit NF4 + Speculative Decoding	Quantized target model with draft model

The same ten domain prompts from part_c_prompts_10.json were used across the three configurations.

Greedy decoding, selected in Part C1, was used for all three configurations.

The experiment completed 30 generations, with ten prompts evaluated for each configuration.

Performance Metrics

Throughput = Generated tokens / Generation time
VRAM reduction (%) =
    (Baseline VRAM - Optimized VRAM)
    / Baseline VRAM × 100

Production Cost Calculation

The assignment specifies a Tesla T4 reference hourly rate of ₹3.50.

Cost per 1 million tokens =
    (1,000,000 / Throughput)
    × (Hourly rate / 3,600)

For the Tesla T4:

Cost per 1 million tokens = 972.22 / Throughput

The final cost estimates use the T4 reference rate of ₹3.50 per hour.

The initial benchmark cost calculation used the A100 reference rate of ₹12 per hour. These estimates were subsequently corrected to the applicable T4 rate without changing the measured throughput.

The resulting costs represent estimated generation costs under the assignment’s GPU pricing assumptions. They exclude additional infrastructure, networking, idle capacity and operational expenses.

Production Benchmark Results

Configuration	Peak VRAM (GB)	Throughput (tokens/s)	Cost per 1M Tokens (₹)
BF16 baseline	6.194	18.465	52.652
4-bit NF4	2.255	13.574	71.624
4-bit NF4 + Speculative	3.293	9.729	99.932

Generation Time Comparison

Configuration	Generated Tokens	Total Generation Time (s)
BF16 baseline	1,500	81.234
4-bit NF4	1,500	110.505
4-bit NF4 + Speculative	1,500	154.180

Comparison Against BF16 Baseline

Metric	4-bit NF4	NF4 + Speculative
Peak VRAM reduction	63.59%	46.84%
Throughput reduction	26.49%	47.31%
Estimated generation cost increase	36.03%	89.80%

Detailed Inference

Standalone NF4 reduced peak GPU memory utilization by approximately 63.59%, decreasing from 6.194 GB to 2.255 GB.

However, throughput decreased by 26.49%, and estimated generation cost increased by 36.03%.

NF4 combined with speculative decoding reduced memory utilization by 46.84% relative to the baseline, but throughput decreased by 47.31% and estimated generation cost increased by 89.80%.

On this relatively small model and single-request workload, weight dequantization and draft-token verification overhead are plausible contributors to the observed performance degradation. These overheads were not measured separately.

The results demonstrate that reduced model memory requirements do not necessarily translate into higher inference throughput or lower generation costs.

Production Deployment Recommendation

The unquantized BF16 baseline with greedy decoding is recommended for the measured workload because it achieved the highest throughput of 18.465 tokens per second and the lowest estimated cost of ₹52.652 per million tokens.

Standalone NF4 quantization is an alternative when GPU memory is constrained, requiring only 2.255 GB of peak GPU memory.

Speculative decoding is not recommended for the evaluated hardware and model configuration because it reduced throughput, increased latency and provided no consistent response-quality improvement.

The recommendation is specific to the measured single-request workload. Concurrent serving, larger models and GPUs with native BF16 acceleration may produce different optimization trade-offs.

For production deployment on T4 hardware, FP16 should be evaluated separately because native BF16 acceleration is unavailable.

⸻

Part C Result Provenance

The checked-in benchmark evidence is available under part_c_results/recovered/.

These files were reconstructed from saved notebook and runtime outputs because the original runtime result files were unavailable.

Experiment	Available Evidence
C1	Recovered generated responses and rounded throughput measurements
C2	Paired standard and speculative responses with performance measurements
C3	Aggregate GPU memory, throughput and cost comparison
C3 response sample	One recovered response with unknown prompt association

The original C1 per-run latency records, complete C3 per-prompt results and original runtime metadata were not fully recovered.

The recovered evidence is maintained separately to distinguish reconstructed results from original raw benchmark outputs.

part_c_results/
└── recovered/
    └── part_c_recovery/
        ├── README.md
        ├── decoding_recovered.csv
        ├── decoding_recovered.jsonl
        ├── speculative_recovered.csv
        ├── speculative_recovered.jsonl
        ├── cost_summary_recovered.csv
        ├── cost_summary_recovered.jsonl
        └── quantization_unmapped_sample.json

The detailed experimental analysis is documented in Sections 10–12 of Report.pdf.

Running Part C

Use a CUDA-enabled GPU environment with sufficient CPU RAM, GPU memory and disk storage.

Install the compatible dependencies listed in requirements.txt.

The notebook provides the experimental configuration, benchmark execution and result comparison sections.

Alternatively, execute the benchmark script directly from the repository root.

C1 — Decoding Strategies

python3 part_c_benchmark.py \
    --stage decoding \
    --hourly-rate 3.5 \
    --allow-download

C2 — Speculative Decoding

python3 part_c_benchmark.py \
    --stage speculative \
    --best-strategy greedy \
    --hourly-rate 3.5 \
    --allow-download

C3 — Quantization and Production Cost

python3 part_c_benchmark.py \
    --stage quantization \
    --best-strategy greedy \
    --hourly-rate 3.5 \
    --allow-download

The --allow-download option permits downloading the target or draft checkpoint when it is not already cached.

The hourly rate should be selected according to the GPU used for the experiment.

A fresh execution generates the following benchmark artifacts:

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

Export the executed notebook with visible outputs using:

jupyter nbconvert --to html Part_C_Inference_Optimization.ipynb

⸻

Experimental Environment

Different computational environments were used across the assignment stages.

Component	Part A	Part B	Part C
Hardware	Apple M4	NVIDIA RTX PRO 6000 Blackwell	NVIDIA Tesla T4
Available memory	16 GB unified memory	96 GB VRAM	15 GiB VRAM
Acceleration	Apple MPS	CUDA	CUDA
Base model	Qwen2.5-3B-Instruct	Qwen2.5-3B-Instruct	Qwen2.5-3B-Instruct
Precision	BF16	NF4 with BF16 computation	BF16 / NF4 with BF16 compute

Parts B1–B3 were executed in the BITS Prayogshala remote lab using Kubeflow.

Part C benchmarks were executed in a CUDA-enabled GPU environment.

Part C Software Environment

Component	Version
Python	Not recorded in the final report
PyTorch	2.14.1+cu130
Transformers	5.26.0 — installation pin
Accelerate	Not recorded
BitsAndBytes	0.50.2 — installation pin
PEFT	Not used in mandatory Part C experiments
Hugging Face Hub	2.8.0 — installation log
NVIDIA Driver	580.82.07
Driver-reported CUDA compatibility	13.0
GPU reference hourly rate	₹3.50

The final Part C benchmark uses dtype=torch.bfloat16 and use_kernels=False.

The Tesla T4 does not provide native BF16 acceleration. This hardware limitation must be considered when interpreting the measured throughput.

Performance comparisons across different hardware environments are not used to establish Part C optimization speedups.

⸻

Technical Challenges and Resolutions

Several practical engineering challenges were encountered during implementation and earlier GPU execution attempts.

Challenge	Root Cause	Resolution
Missing PyTorch	Required package unavailable in base environment	Installed CUDA-compatible PyTorch
Missing Transformers	Incomplete dependency installation	Installed compatible Transformers version
Dependency conflicts	Incompatible Hugging Face and platform dependencies	Created isolated Python environments during earlier attempts
Incorrect notebook kernel	Notebook used a different Python interpreter	Verified and configured the appropriate interpreter
Insufficient disk space	Model downloads targeted limited home storage	Redirected model cache to storage with sufficient capacity
Unsupported dtype argument	Older Transformers API	Used torch_dtype in the earlier Transformers 4.51.3 environment
Unsupported use_kernels argument	Older Transformers API	Removed the unsupported parameter in the earlier environment
Deprecated cache configuration	Legacy Transformers cache variables	Configured Hugging Face cache environment variables
Limited container RAM	Approximately 1.2 GiB container memory limit	Investigated resource allocation and revised execution configuration
GPU scheduling restrictions	Namespace quota and accelerator availability	Used an available CUDA-enabled execution environment
Limited session duration	Remote execution session expiration	Stage-wise execution and preservation of available results
Missing original benchmark artifacts	Runtime files were not retained	Reconstructed available evidence from saved notebook outputs
Incorrect initial GPU hourly rate	A100 pricing applied to T4 measurements	Recalculated costs using ₹3.50/hour

The earlier A100 execution attempts used Transformers 4.51.3 and required compatibility changes.

The final T4 benchmark used the newer Transformers 5.26.0 configuration with the original dtype and use_kernels=False arguments.

These challenges highlight the importance of resource monitoring, dependency compatibility, environment reproducibility and persistent benchmark artifact storage.

⸻

Limitations

* The corpus is restricted to eleven technical documents.
* Networking and Ubuntu troubleshooting have fewer supporting instruction examples than AWS EC2.
* Synthetic instruction generation can introduce inaccurate or incomplete responses.
* Lexical groundedness filtering does not guarantee factual correctness.
* Only three prompts were used for baseline and adapter evaluation.
* Only one LoRA adapter configuration was trained.
* The manual evaluation score did not improve after fine-tuning.
* Different hardware environments were used across assignment stages.
* All C1 responses reached the configured 150-token generation limit.
* The Tesla T4 does not provide native BF16 acceleration.
* Draft-token acceptance statistics were not recorded.
* Original raw Part C runtime outputs were not fully retained.
* Production cost estimates exclude infrastructure and operational overhead.
* Production benchmarks represent a single-request workload rather than concurrent enterprise serving.

Future Enhancements

* Expansion of the technical documentation corpus.
* Improved balancing across troubleshooting domains.
* Expert-reviewed instruction datasets.
* Semantic and factual groundedness validation.
* Larger evaluation datasets.
* Comparison of multiple LoRA adapter configurations.
* Retrieval-Augmented Generation for current technical documentation.
* Automated command and configuration validation.
* Continuous monitoring of production latency and throughput.
* Evaluation of merged adapters.
* Combined QLoRA, NF4 quantization and speculative decoding.
* Controlled BF16-versus-FP16 benchmarking on T4 hardware.
* Benchmarking on GPUs with native BF16 acceleration.
* Draft-token acceptance measurement.
* Concurrent and batched inference benchmarking.
* Incremental persistence of benchmark outputs.
* Safety checks for potentially destructive troubleshooting commands.

⸻

Conclusion

This assignment demonstrates an end-to-end approach to developing a domain-specific troubleshooting assistant using a pretrained large language model.

A technical corpus containing eleven official documentation sources was successfully constructed and validated. The preprocessing pipeline retained 3,607 useful technical chunks.

A supervised instruction dataset containing 708 accepted instruction–response pairs was generated and used to fine-tune Qwen2.5-3B-Instruct through QLoRA.

The high-capacity adapter updated approximately 0.39% of the model parameters while achieving a 34.95% reduction in evaluation loss and a 57.04% reduction in perplexity.

Qualitative evaluation demonstrated improved response structure, domain terminology and natural response completion. Nevertheless, the unchanged manual evaluation score highlights the continuing importance of factual validation and training-data quality.

Part C completed all 57 benchmark generations on Tesla T4 hardware.

Greedy decoding was selected for consistency and competitive throughput. Speculative decoding reduced throughput across all three evaluation prompts.

The unquantized baseline achieved 18.465 tokens per second at an estimated cost of ₹52.652 per million tokens.

NF4 reduced peak memory utilization by 63.59% but increased estimated generation cost to ₹71.624 per million tokens. NF4 combined with speculative decoding increased the estimated cost to ₹99.932 per million tokens.

The BF16 baseline with greedy decoding is recommended for the measured workload. Standalone NF4 is an alternative when GPU memory is the primary deployment constraint.

Overall, the completed experiments demonstrate that parameter-efficient fine-tuning can improve domain response characteristics without updating the entire model.

Reliable enterprise deployment additionally requires rigorous factual evaluation, controlled inference benchmarking, hardware-aware optimization and evidence-based production decisions.

⸻

Repository Structure

Path	Contents
Reference_Docs/	Source technical PDFs
domain_corpus/	Original extracted text files
cleaned_corpus/	Cleaned TXT files and cleaned_chunks.json
pdf_to_txt.py	PDF text extraction implementation
clean_corpus.py	Corpus preprocessing and cleaning implementation
notebooks/	Part A notebook and HTML export
baseline_inference.py	Baseline inference implementation
baseline_results/	Baseline responses, architecture reports and evaluation results
verification/	Corpus validation, statistics, rejected chunks and coverage reports
domain_prompts.json	Three fixed domain evaluation prompts
build_instruction_dataset.py	Synthetic instruction generation implementation
instruction_dataset.jsonl	Final instruction–response dataset
instruction_data/	Training/evaluation split, generation prompt and supporting dataset files
Part_B1_Instruction_Dataset.ipynb	Part B1 executed notebook
Part_B1_Instruction_Dataset.html	Part B1 HTML export
Part_B2_B3_QLoRA_FineTuning.ipynb	Part B2/B3 executed notebook
Part_B2_B3_QLoRA_FineTuning.html	Part B2/B3 HTML export
b2_results/	QLoRA training summary, evaluation loss and training curves
b3_results/	Baseline and fine-tuned model evaluation outputs
part_c_benchmark.py	Part C benchmark implementation
part_c_prompts_10.json	Ten fixed production benchmark prompts
Part_C_Inference_Optimization.ipynb	Part C benchmark notebook
part_c_results/recovered/	Recovered Part C experimental evidence
Report.pdf	Complete assignment report
Report.docx	Editable assignment report
requirements.txt	Python dependency configuration
README.md	Project documentation

References

1. BITS Pilani — Assignment 1B: Domain LLM Adaptation & Production Optimization.
2. Qwen2.5-3B-Instruct.
3. Qwen2.5-0.5B-Instruct.
4. Cisco Technical Support Documentation.
5. Ubuntu Server Documentation.
6. Amazon Web Services Documentation.
7. Microsoft Learn.
8. Hugging Face Transformers.
9. Hugging Face PEFT.
10. BitsAndBytes Documentation.
11. Dettmers et al. — QLoRA: Efficient Finetuning of Quantized LLMs.
12. Leviathan et al. — Fast Inference from Transformers via Speculative Decoding.

Assignment Report

The complete experimental methodology, performance comparisons, qualitative observations, technical challenges, limitations and deployment recommendations are available in Report.pdf.
