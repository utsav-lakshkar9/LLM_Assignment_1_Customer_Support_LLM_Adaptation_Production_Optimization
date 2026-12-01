# Corpus Coverage Verification

**Assignment 1B — Domain LLM Adaptation & Production Optimization**  
**Variant 2 — Troubleshooting Assistant for Customer Support**  
**Part A | Person 1 | Review: 1 December 2026**

## 1. Objective and Methodology

The objective of this assessment is to verify whether the retained domain corpus provides sufficient technical information to support the three selected baseline troubleshooting prompts.

The initial assessment involved nine cleaned TXT files retrieved from the [GitHub corpus directory](https://github.com/utsav-lakshkar9/LLM_Assignment_1_Customer_Support_LLM_Adaptation_Production_Optimization/tree/main/cleaned_corpus). The documents were searched case-insensitively for relevant diagnostic terms, and corresponding technical passages were manually inspected.

Following the identification of a coverage gap in Ubuntu NTFS troubleshooting, two additional technical documents were incorporated into the corpus. The preprocessing and automated validation pipeline was executed again, increasing the total number of source documents to eleven. Both newly retained documents were manually inspected for relevant technical content.

Page numbers referenced in this report correspond to retained PDF page markers rather than printed document page numbers.

The following qualitative criteria were used to assess corpus coverage:

| Coverage Level | Definition |
|---|---|
| Strong | Directly relevant technical information and troubleshooting procedures are available. |
| Moderate | Relevant general troubleshooting procedures are available, but scenario-specific information is limited. |
| Insufficient | No directly relevant troubleshooting procedure was identified. |

This assessment evaluates technical knowledge coverage rather than retrieval accuracy or model training effectiveness.

## 2. Corpus Structural Validation

The initial corpus consisted of nine technical documents. Following the manual coverage assessment, two additional Ubuntu NTFS references were incorporated to improve operating system troubleshooting coverage.

### 2.1 Corpus Statistics Comparison

| Metric | Initial Corpus | Final Corpus | Change |
|---|---:|---:|---:|
| Total Documents | 9 | 11 | +2 |
| Original Chunks | 3,658 | 3,666 | +8 |
| Cleaned Chunks | 3,599 | 3,607 | +8 |
| Rejected Chunks | 59 | 59 | 0 |
| Retention Rate | 98.39% | 98.39% | Unchanged |
| Rejection Rate | 1.61% | 1.61% | Unchanged |
| Original Words | 1,384,873 | 1,388,256 | +3,383 |
| Cleaned Words | 1,352,564 | 1,355,942 | +3,378 |
| Word Reduction | 2.33% | 2.33% | Unchanged |
| Original Characters | 9,618,702 | 9,639,536 | +20,834 |
| Cleaned Characters | 9,242,205 | 9,262,991 | +20,786 |
| Character Reduction | 3.91% | 3.91% | Unchanged |
| Exact Duplicate Chunks | 0 | 0 | 0 |
| Maximum Cleaned Chunk Size | 692 | 692 | 0 |

### 2.2 Automated Validation Results

| Validation Metric | Final Result |
|---|---:|
| Passed Checks | 20 |
| Failed Checks | 0 |
| Warnings | 0 |
| Chunks Above Target Size | 11 |
| Chunks Above Upper Limit | 0 |
| Exact Duplicate Chunks | 0 |

### 2.3 Rejection Summary

| Rejection Category | Initial Corpus | Final Corpus |
|---|---:|---:|
| Length Filtering | 5 | 5 |
| Exact Duplication | 0 | 0 |
| Near Duplication | 21 | 21 |
| Language Filtering | 33 | 33 |
| **Total** | **59** | **59** |

The final corpus contains 3,607 retained chunks and 1,355,942 words. All 20 automated validation checks passed with zero failures and zero warnings.

The incorporation of the additional technical documents resulted in a net increase of eight retained chunks without increasing the total number of rejected chunks.

These statistics were obtained from the committed [validation report](../cleaned_corpus/validation_report.txt). Automated validation establishes structural consistency but does not independently establish semantic completeness or technical correctness.

## 3. Corpus Coverage Summary

| ID | Troubleshooting Scenario | Initial Coverage | Final Coverage | Decision |
|---|---|---|---|---|
| 1 | Router disconnects every 30 minutes | Moderate | Moderate | Retain |
| 2 | Ubuntu 22.04 external NTFS drive fails to mount | Insufficient | Strong | Coverage gap addressed |
| 3 | AWS EC2 unreachable after security group modification | Strong | Strong | Retain |

The initial assessment identified insufficient technical coverage for Ubuntu NTFS troubleshooting. This gap was addressed by incorporating two version-specific Ubuntu technical references.

Networking coverage remains moderate because the corpus provides general connectivity troubleshooting procedures but does not contain a directly applicable procedure for diagnosing periodic 30-minute router disconnections.

AWS EC2 connectivity troubleshooting remains strongly supported by the retained technical documentation.

## 4. Evidence by Prompt

### P1 — Networking

**Prompt:**

My router drops its internet connection every 30 minutes. How can I diagnose and troubleshoot this issue?

#### Supporting Corpus Evidence

| Cleaned Source | PDF Page Markers | Evidence |
|---|---|---|
| CISCO Troubleshooting TCP:IP.txt | 9–10 | Ping, traceroute, round-trip time and MTU troubleshooting. Ping failure does not necessarily establish loss of connectivity. |
| 200633-Troubleshooting-interface-down-issues.txt | 2–3, 7 | Local loopback and VRF ping tests isolate port, cable, SFP and remote-end problems. These are enterprise router procedures rather than universal home-router instructions. |
| Fix Wi-Fi connection issues in Windows _ Microsoft Support.txt | 7, 10–11, 12–13 | Default gateway ping, modem isolation, ISP escalation, frequent Wi-Fi disconnections, power settings and DNS diagnostics. |

#### Identified Coverage Limitations

No directly applicable procedure for diagnosing a recurring 30-minute home-router failure was identified.

DHCP lease references were identified in the Ubuntu Server documentation and AWS EC2 documentation. However, these references concern Kea DNS updates, Windows guest agent lease expiration and EC2 network interface refresh operations rather than home-router troubleshooting.

Additional scenario-specific knowledge concerning WAN DHCP lease renewal, router event logs, wired-versus-wireless isolation and periodic connectivity failures could improve coverage.

The recurring interval alone does not establish DHCP lease renewal as the root cause.

#### Final Assessment

**Coverage: Moderate**

The retained corpus provides sufficient general networking troubleshooting information to support domain adaptation, although some scenario-specific diagnostic knowledge remains limited.

The original baseline prompt is retained unchanged.

### P2 — Operating System

**Prompt:**

I am using Ubuntu 22.04 and my external NTFS drive fails to mount with a 'wrong filesystem type' error. How can I troubleshoot and resolve this issue?

#### Initial Corpus Evidence

| Cleaned Source | PDF Page Markers | Evidence |
|---|---|---|
| canonical-ubuntu-server-documentation-readthedocs-hosted-com-en-latest.txt | 29 | General removable-media and manual mount directories. |
| Same | 181–182 | `lsblk -f` and `blkid` in a LUKS encryption procedure. These provide transferable device identification concepts but are not NTFS-specific instructions. |
| Same | 840 | NTFS mentioned in a glossary definition of the Windows Update Sequence Number. |
| ec2-ug.txt | 2210, 2235, 2265, 3270, 3358, 3371, 3488 | Eight NTFS references concerning Windows disk initialization, formatting, permissions, encryption and mounting rather than Ubuntu NTFS recovery. |

Across the initial nine cleaned TXT files, the whole-word term `NTFS` occurred nine times, including one occurrence in the Ubuntu Server documentation and eight occurrences in the AWS EC2 documentation.

The terms `ntfs-3g` and `wrong filesystem type` did not occur in the initial corpus.

The initial assessment therefore identified insufficient direct technical coverage for NTFS driver functionality, filesystem mounting, Windows hibernation, dirty volume handling and safe filesystem recovery.

#### Corpus Coverage Enhancement

To address the identified coverage gap, the following official Ubuntu 22.04 LTS (Jammy) technical references were incorporated into the corpus:

1. [Ubuntu Manpage — ntfs-3g: Third Generation Read/Write NTFS Driver](https://manpages.ubuntu.com/manpages/jammy/man8/ntfs-3g.8.html)
2. [Ubuntu Manpage — ntfsfix: Fix Common Errors and Force Windows to Check NTFS](https://manpages.ubuntu.com/manpages/jammy/man8/ntfsfix.8.html)

Both documents were extracted, cleaned and incorporated into the final domain corpus using the existing preprocessing pipeline.

#### Additional Corpus Evidence

| Cleaned Source | PDF Page Markers | Evidence |
|---|---|---|
| Ubuntu Manpage_ ntfs-3g - Third Generation Read_Write NTFS Driver.txt | 2 | NTFS driver functionality and manual mounting syntax. |
| Same | 2–3 | Windows hibernation, Fast Startup and filesystem consistency considerations. |
| Same | 5–6 | FUSE-related configuration and debugging functionality. |
| Same | 8–9 | Recovery options, read-only mounting and warnings concerning removal of Windows hibernation data. |
| Same | 13–14 | Manual mounting examples, permissions, read-only access, unmounting and filesystem configuration. |
| Ubuntu Manpage_ ntfsfix - fix common errors and force Windows to check NTFS.txt | 2 | Repair of fundamental NTFS inconsistencies, journal resetting and limitations compared with Windows `chkdsk`. |
| Same | 3 | Dirty volume flag handling and non-writing diagnostic mode. |
| Same | 4 | Availability of ntfsfix through the ntfs-3g package. |

#### Technical Coverage Comparison

| Technical Knowledge | Initial Coverage | Final Coverage |
|---|---|---|
| NTFS driver functionality | Missing | Covered |
| NTFS package identification | Missing | Covered |
| Manual NTFS mounting commands | Missing | Covered |
| Read-only mounting | Missing | Covered |
| Windows hibernation handling | Missing | Covered |
| Windows Fast Startup considerations | Missing | Covered |
| Dirty volume handling | Missing | Covered |
| Basic NTFS filesystem repair | Missing | Covered |
| Non-writing diagnostic checks | Missing | Covered |
| Limitations of ntfsfix | Missing | Covered |
| Device and filesystem identification | Partial | Partial |
| Explicit package installation procedure | Missing | Partial |

#### Relevance to Baseline Model Limitations

The baseline model incorrectly described ntfs-3g as a kernel module.

The extended 512-token response also recommended executing `sudo modprobe ntfs-3g` and adding ntfs-3g to `/etc/modules`.

These recommendations are technically incorrect because ntfs-3g is a userspace filesystem driver.

The newly incorporated technical documentation provides direct evidence of supported NTFS mounting commands and FUSE-related functionality, establishing a stronger technical foundation for subsequent domain adaptation.

The documents also distinguish limited NTFS repair functionality from comprehensive Windows filesystem checking and provide warnings concerning filesystem consistency and potential data loss.

Repair operations should only be considered after verifying the correct device and taking appropriate data protection precautions. Read-only access and non-writing diagnostic checks should be preferred where appropriate.

#### Remaining Coverage Limitations

Although the additional references substantially improve NTFS troubleshooting coverage, the corpus does not provide a complete end-to-end procedure specifically addressing the exact reported error message.

Explicit package installation instructions, comprehensive device identification and kernel log-based diagnosis remain partially supported.

These limitations should be considered when preparing instruction-response examples and evaluating adapted model responses.

#### Final Assessment

**Initial Coverage: Insufficient**

**Final Coverage: Strong**

The addition of the two version-specific Ubuntu technical references substantially addresses the identified NTFS knowledge gap and provides sufficient directly relevant technical material for subsequent domain adaptation.

The original baseline prompt and generated responses are retained unchanged because baseline inference was performed without corpus context or domain-specific fine-tuning.

### P3 — Cloud Infrastructure

**Prompt:**

My AWS EC2 instance became unreachable after I modified its security group. How can I diagnose the issue and restore connectivity?

#### Supporting Corpus Evidence

| Cleaned Source | PDF Page Markers | Evidence |
|---|---|---|
| ec2-ug.txt | 3846, 3848 | Dedicated Linux connection troubleshooting and instance readiness/status checks. |
| Same | 3849 | Effective inbound security group rules, SSH port 22 and current client public IP address. |
| Same | 3850 | Internet gateway attachment, subnet route tables and inbound SSH/outbound ephemeral ports for network ACLs. |
| Same | 3851 | ACL return traffic, client firewall, public IPv4 address and CPU/CloudWatch metrics. |
| Same | 3656, 3659 | Instance and system status checks. |
| Same | 1498 | Warning against unrestricted SSH/RDP access in production environments. |

#### Technical Coverage

The retained AWS EC2 documentation provides directly applicable procedures for diagnosing public SSH connectivity issues, including:

- Security group configuration and inbound access rules.
- Client IP address and CIDR configuration.
- Instance readiness and status checks.
- Subnet route tables and internet gateway configuration.
- Network ACL rules and return traffic.
- Public IP address verification.
- Client firewall restrictions.
- CloudWatch monitoring and instance health.

The corpus supports restoring connectivity through least-privilege security group configurations rather than indiscriminately opening network ports.

For private connectivity or alternative connection methods, troubleshooting procedures should be adapted to the corresponding network architecture.

#### Final Assessment

**Coverage: Strong**

The retained AWS EC2 documentation provides substantial scenario-specific troubleshooting information and is suitable for subsequent domain adaptation.

The original baseline prompt is retained unchanged.

## 5. Handover Recommendations

The final corpus consists of eleven technical documents containing 3,607 retained chunks and 1,355,942 words.

The identified Ubuntu NTFS coverage gap has been substantially addressed through the incorporation of two targeted technical references.

The following recommendations apply to subsequent instruction dataset preparation and model adaptation:

- Use the final cleaned corpus as the technical knowledge source for instruction-response dataset generation.
- Preserve all original baseline prompts, generated responses and inference configurations.
- Exclude the exact evaluation prompts, reference answers and near paraphrases from training examples to reduce evaluation leakage.
- Generate distinct, technically accurate instruction-response examples supported by the retained documentation.
- Balance training examples across networking, operating system and cloud infrastructure troubleshooting rather than sampling solely in proportion to document length.
- Preserve source attribution where practical to support technical verification and reproducibility.
- Prioritize technically correct, safe and actionable troubleshooting procedures.
- Treat the remaining networking-specific coverage limitation as a documented constraint rather than assuming complete domain coverage.
- Use consistent prompts, generation budgets and decoding configurations when comparing baseline and domain-adapted model performance.

No further corpus expansion is considered necessary for the current assignment scope.

## 6. Limitations

The initial nine cleaned TXT files were searched for relevant diagnostic terms, and both newly incorporated Ubuntu documents were subsequently inspected.

However, not every paragraph in the complete corpus was manually assessed. Keyword-based searches do not guarantee exhaustive semantic coverage.

The cleaned JSON records, raw PDFs, rejected chunks and Excel statistics were not independently reconciled as part of this manual coverage assessment. Structural validation results were obtained from the committed automated validation report.

The coverage classifications represent qualitative judgments based on the retained technical evidence rather than measured retrieval accuracy, model performance or official assignment marks.

The inclusion of additional technical documentation does not guarantee that the domain-adapted model will generate factually correct responses. Subsequent evaluation is required to determine whether domain adaptation improves troubleshooting accuracy, completeness and reliability.

## 7. Conclusion

The manual corpus coverage assessment identified an important technical knowledge gap in Ubuntu NTFS troubleshooting.

This gap was substantially addressed by incorporating two additional official Ubuntu 22.04 LTS technical references and regenerating the domain corpus using the existing preprocessing pipeline.

The final corpus contains:

- 11 technical source documents.
- 3,607 cleaned chunks.
- 1,355,942 cleaned words.
- 98.39% chunk retention.
- Zero exact duplicate chunks.
- 20 successful automated validation checks with zero failures and zero warnings.

The final coverage assessment establishes moderate coverage for networking troubleshooting and strong coverage for Ubuntu NTFS and AWS EC2 connectivity troubleshooting.

The corpus provides a suitable technical foundation for subsequent instruction-response dataset generation and domain-specific LLM adaptation, subject to the documented limitations.

The original baseline inference results remain unchanged and will serve as the reference for evaluating the effectiveness of domain adaptation.