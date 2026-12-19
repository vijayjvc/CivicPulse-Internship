

\# CivicPulse – VUVL Service Analytics

\## BRD Open Questions and Assumptions



\*\*Project:\*\* CivicPulse – VUVL Service Analytics  

\*\*Status:\*\* Open – Pending Client Clarification  

\*\*Reporting period:\*\* November 2025 – October 2026



\### 1. Restoration timestamp confirmation

\- \*\*BRD reference:\*\* R12

\- \*\*Question:\*\* Does CLOSED\_AT represent the actual restoration time?

\- \*\*Clarification required:\*\* Confirm the correct timestamp to calculate restoration duration if CLOSED\_AT is not the actual restoration time.

\- \*\*Status:\*\* Pending client confirmation.



\### 2. Missing feeder assignment

\- \*\*BRD reference:\*\* R15

\- \*\*Question:\*\* How should complaints with missing FEEDER values be assigned to grouped events?

\- \*\*Clarification required:\*\* Confirm the event grouping approach for records without feeder information.

\- \*\*Status:\*\* Pending client confirmation.



\### 3. Definition of event restoration

\- \*\*BRD reference:\*\* R17

\- \*\*Question:\*\* What percentage or number of dockets qualifies as "most dockets closed" when determining event restoration time?

\- \*\*Clarification required:\*\* Obtain the client's agreed event-restoration calculation rule.

\- \*\*Status:\*\* Pending client confirmation.



\### 4. Mixed subdivision classification

\- \*\*BRD reference:\*\* R19

\- \*\*Question:\*\* How should the three mixed urban/rural subdivisions be classified?

\- \*\*Clarification required:\*\* Obtain the official urban/rural classification mapping.

\- \*\*Status:\*\* Pending client confirmation.



\### 5. Agricultural consumer standard

\- \*\*BRD reference:\*\* Business rules

\- \*\*Question:\*\* Should AG consumers follow the rural restoration standard?

\- \*\*Clarification required:\*\* Confirm the applicable restoration targets for agricultural consumers.

\- \*\*Status:\*\* Pending client confirmation.



\### 6. August 2026 source-file format

\- \*\*BRD reference:\*\* Source-file review

\- \*\*Question:\*\* Why does the August 2026 source file have a different format?

\- \*\*Clarification required:\*\* Confirm whether the format difference is expected and whether any additional transformation rules are required.

\- \*\*Status:\*\* Pending client confirmation.



\---



\## Additional source documents required



The following supporting documents were not available in the local source folder during project verification:



1\. Official urban/rural subdivision mapping.

2\. Planned shutdown register.

3\. VUVL monthly regulatory report format (`VUVL\_report\_formats.pdf`).



The restoration target file `VUVL\_dockets\_targets.csv` is available.



\## Implementation approach



\- Do not invent missing business rules or classifications.

\- Retain unallocated subdivision records as Unallocated.

\- Keep unresolved regulatory and event-based calculations clearly identified.

\- Update the implementation only after receiving official clarification.

\- Preserve the original monthly source files.



\*\*Conclusion:\*\* The available data pipeline and repeat-load checks have passed. The above business-rule clarifications remain open and must be resolved before claiming full BRD compliance.



