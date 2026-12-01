# Variant 2 — Troubleshooting Assistant for Customer Support

## Assignment 1 — Domain LLM Adaptation & Production Optimization

Completing this pipeline — from domain PDFs to a fine-tuned, quantized, production-benchmarked domain LLM — gives students direct, hands-on experience with the adaptation and serving workflow used by AI engineering teams building real-world LLM products. 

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

The domain corpus was constructed from eleven technical documents covering AWS, Ubuntu, Cisco and Microsoft troubleshooting documentation. The extracted text underwent Unicode normalization, noise removal, paragraph-based chunking, minimum-length filtering, corpus-wide exact deduplication, document-level near-duplicate detection using TF-IDF and cosine similarity, and automated language filtering.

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