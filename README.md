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
|5|AWS|AWS User Support Guide|[AWS support-ug.pdf](https://docs.aws.amazon.com/pdfs/awssupport/latest/user/support-ug.pdf#troubleshooting)|
|6|AWS|Amazon Elastic Compute Cloud|[ec2-ug.pdf](https://docs.aws.amazon.com/pdfs/AWSEC2/latest/UserGuide/ec2-ug.pdf#TroubleshootingInstancesConnecting)|
|7|Microsoft|Fix Wi-Fi connection issues in Windows|[Fix Wi-Fi connection issues in Windows _ Microsoft Support.pdf](https://support.microsoft.com/en-us/windows/experience/connectivity-networking/fix-wi-fi-connection-issues-in-windows?)|
|8|Microsoft|Troubleshoot Remote Desktop connections to an Azure virtual machine|[Cannot connect with RDP to a Windows VM in Azure - Virtual Machines _ Microsoft Learn.pdf](https://learn.microsoft.com/en-us/troubleshoot/azure/virtual-machines/windows/troubleshoot-rdp-connection?)
|9|Microsoft|How to check Microsoft 365 service health|[How to check Microsoft 365 service health - Microsoft 365 Enterprise _ Microsoft Learn.pdf](https://learn.microsoft.com/en-us/microsoft-365/enterprise/view-service-health?view=o365-worldwide)

## Corpus Cleaning and Validation

## Corpus Cleaning and Validation

The domain corpus was constructed from nine technical documents covering AWS, Ubuntu, Cisco and Microsoft troubleshooting documentation. The extracted text underwent Unicode normalization, noise removal, paragraph-based chunking, minimum-length filtering, corpus-wide exact deduplication, document-level near-duplicate detection using TF-IDF and cosine similarity, and automated language filtering.

A near-duplicate review module was developed to identify the closest retained chunks for each rejected near-duplicate chunk. The review revealed that high textual similarity could result in the removal of distinct technical procedures, commands and configuration information. A human-in-the-loop refinement approach was therefore implemented using a predefined exclusion list to protect 14 relevant technical chunks from near-duplicate rejection.

The final preprocessing pipeline generated 3,658 initial chunks, of which 3,599 were retained and 59 were rejected, resulting in a chunk retention rate of 98.39%. The cleaning process reduced the original word count from 1,384,873 to 1,352,564, representing a reduction of 2.33%.

A separate automated validation module was developed to verify corpus integrity, JSON structure, duplicate detection, chunk lengths, statistical reconciliation and consistency between the cleaned TXT files and JSON records. All 20 automated validation checks passed with zero failures and zero warnings.

Rejected chunks and near-duplicate comparison reports were preserved separately to support manual quality assessment, transparency and reproducibility.