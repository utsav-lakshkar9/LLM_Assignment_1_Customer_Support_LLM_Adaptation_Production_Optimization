# Corpus Coverage Verification

**Assignment 1B — Domain LLM Adaptation & Production Optimization**  
**Variant 2 — Troubleshooting Assistant for Customer Support**  
**Part A | Person 1 | Review: 1 December 2026**

## 1. Objective and methodology

Verify whether the retained corpus supports the three frozen baseline prompts. All nine cleaned TXT files were retrieved from the [GitHub corpus directory](https://github.com/utsav-lakshkar9/LLM_Assignment_1_Customer_Support_LLM_Adaptation_Production_Optimization/tree/main/cleaned_corpus), searched case-insensitively for diagnostic terms, and relevant passages inspected. Page numbers below refer to retained PDF page markers, not printed page numbers. Coverage is a qualitative judgment: strong = directly relevant diagnostic procedures; moderate = useful general procedures but missing scenario-specific diagnosis; insufficient = no directly relevant procedure found. This is not a retrieval accuracy or training effectiveness test.

## 2. Existing structural validation

The committed `validation_report.txt` records 9 documents, 3,658 initial chunks, 3,599 retained chunks, 59 rejected chunks, 98.39% retention, 1,352,564 cleaned words, zero exact duplicates, and 20 passed checks with zero failures or warnings. These are reported pipeline results, not an independently rerun validation. The report explicitly requires manual quality review.

## 3. Coverage summary

| ID | Scenario | Coverage | Decision |
|---|---|---|---|
| 1 | Router disconnects every 30 minutes | Moderate | Retain; supplement periodic fault diagnosis if possible |
| 2 | Ubuntu 22.04 external NTFS drive fails to mount | Insufficient | Add targeted source before dataset finalization |
| 3 | AWS EC2 unreachable after security group change | Strong | Retain |

## 4. Evidence by prompt

### P1 — Networking

Prompt: My router drops its internet connection every 30 minutes. How can I diagnose and troubleshoot this issue?

| Cleaned source | PDF page markers | Evidence |
|---|---|---|
| CISCO Troubleshooting TCP:IP.txt | 9–10 | Ping, traceroute, round-trip time and MTU troubleshooting; ping failure does not necessarily establish loss of connectivity. |
| 200633-Troubleshooting-interface-down-issues.txt | 2–3, 7 | Local loopback and VRF ping tests isolate port, cable, SFP and remote-end problems. These are enterprise router procedures, not universal home-router instructions. |
| Fix Wi-Fi connection issues in Windows _ Microsoft Support.txt | 7, 10–11, 12–13 | Default gateway ping, modem isolation, ISP escalation, frequent Wi-Fi drops, power settings and DNS diagnostics. |

Gap: no directly applicable 30-minute home-router failure procedure was identified. DHCP lease references occur once in Ubuntu (Kea DNS updates, p340) and twice in EC2 (Windows guest agent expiry, p2162; interface refresh during renewal, p2723), not a home-router diagnostic procedure. The exact phrase `lease renewal` occurs once across the corpus. Recommend targeted material on WAN/DHCP renewal, router logs, wired-versus-wireless isolation and periodic failures. Do not assume DHCP is the cause solely from the interval.

### P2 — Operating system

Prompt: I am using Ubuntu 22.04 and my external NTFS drive fails to mount with a 'wrong filesystem type' error. How can I troubleshoot and resolve this issue?

| Cleaned source | PDF page markers | Evidence |
|---|---|---|
| canonical-ubuntu-server-documentation-readthedocs-hosted-com-en-latest.txt | 29 | General removable-media and manual mount directories. |
| Same | 181–182 | `lsblk -f` and `blkid` in a LUKS encryption procedure; transferable diagnostic concepts, not NTFS instructions. |
| Same | 840 | NTFS mentioned in a glossary definition of USN. |
| ec2-ug.txt | 2210, 2235, 2265, 3270, 3358, 3371, 3488 | Eight NTFS references concerning Windows disk initialization, formatting, permissions, encryption and mounting; not Ubuntu NTFS recovery. |

Across all nine TXT files, whole-word `NTFS` occurs nine times (one Ubuntu, eight EC2); `ntfs-3g` and `wrong filesystem type` occur zero times. In the principal Ubuntu file, `lsblk` and `blkid` occur once each. The other seven files contain no whole-word NTFS matches.

Gap: no direct retained procedure for Ubuntu NTFS driver selection, mount errors, Windows hibernation/dirty volumes, filesystem health or safe recovery. Recommend adding a version-appropriate Ubuntu NTFS mounting/troubleshooting reference, including ntfs-3g documentation. These are recommended additions, not claims that the existing corpus contains them. Avoid formatting or repair commands without device verification and data protection. Preserve the original evaluation prompt and baseline results; rerun corpus preprocessing and validation after adding sources. If no source can be added, label this prompt as a coverage-gap/generalization test rather than an in-domain supported test.

### P3 — Cloud infrastructure

Prompt: My AWS EC2 instance became unreachable after I modified its security group. How can I diagnose the issue and restore connectivity?

| Cleaned source | PDF page markers | Evidence |
|---|---|---|
| ec2-ug.txt | 3846, 3848 | Dedicated Linux connection troubleshooting and instance readiness/status checks. |
| Same | 3849 | Effective inbound security group rules, SSH port 22 and current client public IP. |
| Same | 3850 | Internet gateway attachment, subnet route table and inbound SSH/outbound ephemeral ports for network ACLs. |
| Same | 3851 | ACL return traffic, client firewall, public IPv4 and CPU/CloudWatch metrics. |
| Same | 3656, 3659 | Instance and system status checks. |
| Same | 1498 | Warning against unrestricted SSH/RDP access in production. |

This is directly applicable to public SSH connectivity. For private access or other protocols, adapt the diagnosis to the connection method. The corpus supports least-privilege restoration, not indiscriminately opening ports. Retain unchanged.

## 5. Handover recommendations

- Add focused NTFS material before Person 2 freezes the training dataset; optionally supplement periodic router failure material.
- Preserve all original baseline outputs and keep evaluation prompts and near paraphrases out of training examples to reduce leakage. Use source-supported but distinct training scenarios.
- Balance training examples across domains rather than sampling solely in proportion to document length.
- If corpus changes, regenerate statistics, validation and review reports and update README. Baseline inference does not consume corpus context, so corpus additions alone do not require rerunning the baseline.

## 6. Limitations

All nine cleaned TXT files were searched, but not every paragraph was manually assessed. Keyword absence does not prove semantic absence. The cleaned JSON, raw PDFs, rejected chunks and Excel statistics were not independently reconciled in this review. No external documents were downloaded or added. The coverage labels are reviewer judgments, not assignment marks.
