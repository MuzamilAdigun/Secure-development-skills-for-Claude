# Compliance framework sources

Survey date: 2026-11-28

Every framework identifier cited in the rule files must be copied from this file; never cite an identifier from memory.

All identifiers and titles below were copied from the official publisher pages listed under each framework, as served on the survey date. Titles are verbatim (including the publisher's own capitalization and punctuation). Order is the publisher's order.

| Framework | Edition in force | Published | Identifiers listed | Status |
|---|---|---|---|---|
| OWASP Top 10 | 2025 | December 2025 | 10 categories | VERIFIED |
| OWASP API Security Top 10 | 2023 | 2023-06-05 | 10 risks | VERIFIED |
| OWASP ASVS | 5.0.0 | 2025-05-30 | 17 chapters, 80 sections | VERIFIED |
| OWASP MASVS | v2.1.0 | 2024-01-18 | 8 control groups, 24 controls | VERIFIED |
| CWE Top 25 | 2025 | 2025-12-11 | 25 weaknesses | VERIFIED |
| NIST SSDF (SP 800-218) | Version 1.1 | February 2022 | 4 practice groups, 19 practices, 42 tasks | VERIFIED |

## OWASP Top 10

- Edition in force: OWASP Top 10:2025 (final release; the project page states "The most current released version is the OWASP Top 10 2025").
- Publication date: December 2025. The official site shows no explicit release date; in the official repository the release-candidate label was removed from the 2025 pages on 2025-12-24 and the repository README states "We have released the OWASP Top 10:2025 (Final)".
- Previous edition: OWASP Top 10:2021 (marked SUPERSEDED in the official repository). Do not cite `Axx:2021` codes.
- Official URLs read:
  - https://owasp.org/Top10/ (redirects to https://top10.owasp.org/2025/)
  - https://top10.owasp.org/2025/0x00_2025-Introduction/
  - the ten category pages under https://top10.owasp.org/2025/ (for example https://top10.owasp.org/2025/A01_2025-Broken_Access_Control/)
  - https://owasp.org/www-project-top-ten/
  - https://github.com/OWASP/Top10 (README.md and commit history of `2025/docs/en/`)
- Identifier format: `Axx:2025` (two-digit number, colon, year), for example `A01:2025`.

| Code | Title |
|---|---|
| A01:2025 | Broken Access Control |
| A02:2025 | Security Misconfiguration |
| A03:2025 | Software Supply Chain Failures |
| A04:2025 | Cryptographic Failures |
| A05:2025 | Injection |
| A06:2025 | Insecure Design |
| A07:2025 | Authentication Failures |
| A08:2025 | Software or Data Integrity Failures |
| A09:2025 | Security Logging & Alerting Failures |
| A10:2025 | Mishandling of Exceptional Conditions |

Notes:

- Titles above are the headings of each category's own page. The list on the 2025 home page writes the same entries as `A01:2025 - Broken Access Control` (code, space-hyphen-space, title).
- A09:2025 appears with two official spellings: "Security Logging & Alerting Failures" (category page heading and Introduction list) and "Security Logging and Alerting Failures" (home page list, navigation menu, page URL). Use the form in the table.
- Changes from 2021 stated in the 2025 Introduction: A03:2025 Software Supply Chain Failures expands A06:2021 Vulnerable and Outdated Components; A10:2025 Mishandling of Exceptional Conditions is new; Server-Side Request Forgery (A10:2021) was rolled into A01:2025; A07 was renamed from "Identification and Authentication Failures"; A09 was renamed from "Security Logging and Monitoring Failures". `Axx:2021` codes therefore do not map one-to-one to `Axx:2025` codes.

## OWASP API Security Top 10

- Edition in force: OWASP API Security Top 10 2023 (second edition; the 2019 edition is the only other edition published).
- Publication date: 2023-06-05 (project news: "Jun 5th, 2023 - OWASP API Security Top 10 2023 stable version was publicly released").
- Draft or newer edition: none listed on the official site or project news on the survey date.
- Official URLs read:
  - https://owasp.org/API-Security/ (redirects to https://api-security.owasp.org/)
  - https://api-security.owasp.org/editions/2023/en/0x11-t10/
  - the ten risk pages under https://api-security.owasp.org/editions/2023/en/ (for example https://api-security.owasp.org/editions/2023/en/0xa1-broken-object-level-authorization/)
  - https://owasp.org/www-project-api-security/ (News tab, source: https://github.com/OWASP/www-project-api-security/blob/master/tab_news.md)
- Identifier format: `APIn:2023` (no zero padding), for example `API1:2023`, `API10:2023`.

| Code | Title |
|---|---|
| API1:2023 | Broken Object Level Authorization |
| API2:2023 | Broken Authentication |
| API3:2023 | Broken Object Property Level Authorization |
| API4:2023 | Unrestricted Resource Consumption |
| API5:2023 | Broken Function Level Authorization |
| API6:2023 | Unrestricted Access to Sensitive Business Flows |
| API7:2023 | Server Side Request Forgery |
| API8:2023 | Security Misconfiguration |
| API9:2023 | Improper Inventory Management |
| API10:2023 | Unsafe Consumption of APIs |

Note: titles above are the headings of each risk's own page. The summary table on the `0x11-t10` page writes the same entries as `API1:2023 - Broken Object Level Authorization`.

## OWASP ASVS (Application Security Verification Standard)

- Version in force: 5.0.0 ("Stable release", "Published 30 May 2025" on the official site; GitHub release tag `v5.0.0_release`, source tag `v5.0.0`).
- Publication date: 2025-05-30.
- Draft or newer version: the GitHub release named "Bleeding Edge" (tag `latest`) is an automatic build of the master branch and is not a release; its own notes say to use v5.0.0 for production. No 5.x or 6.0 release or release candidate is announced.
- Previous version: 4.0.3 (2021-10-28). Version 5.0 restructured the chapters (the standard states that of the 286 requirements in 4.0.3 only 11 remain unchanged and that the former V1 Architecture chapter was removed), so 4.0.3 chapter numbers and requirement identifiers are not valid for 5.0.0.
- Official URLs read:
  - https://owasp.org/www-project-application-security-verification-standard/ (redirects to https://asvs.owasp.org/)
  - https://asvs.owasp.org/news/
  - https://github.com/OWASP/ASVS/releases
  - https://github.com/OWASP/ASVS/tree/v5.0.0/5.0/en (the 17 chapter files `0x10-V1-...md` to `0x26-V17-...md`, and `0x03-What-is-the-ASVS.md`)

### Requirement identifier format (ASVS 5.0.0)

- Chapters are written `V<chapter>` (for example `V1`), sections `V<chapter>.<section>` (for example `V1.2`).
- Quoted from the standard: "Each requirement has an identifier in the format `<chapter>.<section>.<requirement>`, where each element is a number. For example, `1.11.3`." Requirement identifiers in the requirement tables have no `V` prefix (for example `1.2.5`).
- Preferred citation format, quoted from the standard: "`v<version>-<chapter>.<section>.<requirement>`, where: 'version' is the ASVS version tag. For example: `v5.0.0-1.2.5`". "The `v` preceding the version number in the format should always be lowercase."
- Identifiers without the version element "should be assumed to refer to the latest Application Security Verification Standard content"; always include the version element in rule files: `v5.0.0-<chapter>.<section>.<requirement>`.
- Each requirement carries a level: 1, 2 or 3.
- The official machine-readable exports of 5.0.0 (CSV, JSON) write the same requirement identifiers with a `V` prefix (for example `V1.1.1`); the standard's own text and requirement tables use the unprefixed form shown above.
- This file lists chapters and sections only. Individual requirement numbers and texts (345 requirements in the v5.0.0 source files) are NOT listed here and must be read from the v5.0.0 chapter file before being cited.

### Chapters

| Chapter | Title | Sections | Requirements |
|---|---|---|---|
| V1 | Encoding and Sanitization | 5 | 30 |
| V2 | Validation and Business Logic | 4 | 13 |
| V3 | Web Frontend Security | 7 | 31 |
| V4 | API and Web Service | 4 | 16 |
| V5 | File Handling | 4 | 13 |
| V6 | Authentication | 8 | 47 |
| V7 | Session Management | 6 | 19 |
| V8 | Authorization | 4 | 13 |
| V9 | Self-contained Tokens | 2 | 7 |
| V10 | OAuth and OIDC | 7 | 36 |
| V11 | Cryptography | 7 | 24 |
| V12 | Secure Communication | 3 | 12 |
| V13 | Configuration | 4 | 21 |
| V14 | Data Protection | 3 | 13 |
| V15 | Secure Coding and Architecture | 4 | 21 |
| V16 | Security Logging and Error Handling | 5 | 17 |
| V17 | WebRTC | 3 | 12 |

### Sections

| Section | Title |
|---|---|
| V1.1 | Encoding and Sanitization Architecture |
| V1.2 | Injection Prevention |
| V1.3 | Sanitization |
| V1.4 | Memory, String, and Unmanaged Code |
| V1.5 | Safe Deserialization |
| V2.1 | Validation and Business Logic Documentation |
| V2.2 | Input Validation |
| V2.3 | Business Logic Security |
| V2.4 | Anti-automation |
| V3.1 | Web Frontend Security Documentation |
| V3.2 | Unintended Content Interpretation |
| V3.3 | Cookie Setup |
| V3.4 | Browser Security Mechanism Headers |
| V3.5 | Browser Origin Separation |
| V3.6 | External Resource Integrity |
| V3.7 | Other Browser Security Considerations |
| V4.1 | Generic Web Service Security |
| V4.2 | HTTP Message Structure Validation |
| V4.3 | GraphQL |
| V4.4 | WebSocket |
| V5.1 | File Handling Documentation |
| V5.2 | File Upload and Content |
| V5.3 | File Storage |
| V5.4 | File Download |
| V6.1 | Authentication Documentation |
| V6.2 | Password Security |
| V6.3 | General Authentication Security |
| V6.4 | Authentication Factor Lifecycle and Recovery |
| V6.5 | General Multi-factor authentication requirements |
| V6.6 | Out-of-Band authentication mechanisms |
| V6.7 | Cryptographic authentication mechanism |
| V6.8 | Authentication with an Identity Provider |
| V7.1 | Session Management Documentation |
| V7.2 | Fundamental Session Management Security |
| V7.3 | Session Timeout |
| V7.4 | Session Termination |
| V7.5 | Defenses Against Session Abuse |
| V7.6 | Federated Re-authentication |
| V8.1 | Authorization Documentation |
| V8.2 | General Authorization Design |
| V8.3 | Operation Level Authorization |
| V8.4 | Other Authorization Considerations |
| V9.1 | Token source and integrity |
| V9.2 | Token content |
| V10.1 | Generic OAuth and OIDC Security |
| V10.2 | OAuth Client |
| V10.3 | OAuth Resource Server |
| V10.4 | OAuth Authorization Server |
| V10.5 | OIDC Client |
| V10.6 | OpenID Provider |
| V10.7 | Consent Management |
| V11.1 | Cryptographic Inventory and Documentation |
| V11.2 | Secure Cryptography Implementation |
| V11.3 | Encryption Algorithms |
| V11.4 | Hashing and Hash-based Functions |
| V11.5 | Random Values |
| V11.6 | Public Key Cryptography |
| V11.7 | In-Use Data Cryptography |
| V12.1 | General TLS Security Guidance |
| V12.2 | HTTPS Communication with External Facing Services |
| V12.3 | General Service to Service Communication Security |
| V13.1 | Configuration Documentation |
| V13.2 | Backend Communication Configuration |
| V13.3 | Secret Management |
| V13.4 | Unintended Information Leakage |
| V14.1 | Data Protection Documentation |
| V14.2 | General Data Protection |
| V14.3 | Client-side Data Protection |
| V15.1 | Secure Coding and Architecture Documentation |
| V15.2 | Security Architecture and Dependencies |
| V15.3 | Defensive Coding |
| V15.4 | Safe Concurrency |
| V16.1 | Security Logging Documentation |
| V16.2 | General Logging |
| V16.3 | Security Events |
| V16.4 | Log Protection |
| V16.5 | Error Handling |
| V17.1 | TURN Server |
| V17.2 | Media |
| V17.3 | Signaling |

## OWASP MASVS (Mobile Application Security Verification Standard)

- Version in force: v2.1.0 (latest release of the official repository; the website does not print a version number).
- Publication date: 2024-01-18 (v2.1.0 added the MASVS-PRIVACY group; v2.0.0 was released 2023-04-01).
- Draft or newer version: none; no release after v2.1.0. The control statements on the live website are identical to the v2.1.0 tag.
- Official URLs read:
  - https://mas.owasp.org/MASVS/
  - the eight group pages https://mas.owasp.org/MASVS/05-MASVS-STORAGE/ to https://mas.owasp.org/MASVS/12-MASVS-PRIVACY/
  - https://github.com/OWASP/masvs/releases
  - https://github.com/OWASP/masvs/tree/v2.1.0/controls (the 24 control files)
- Identifier format: group `MASVS-<GROUP>`, control `MASVS-<GROUP>-<n>`, for example `MASVS-STORAGE-1`. The MASVS v2.1.0 text says the former three verification levels (L1, L2 and R) were reworked as "MAS Testing Profiles" and moved over to the OWASP MASTG; control identifiers carry no level.

### Control groups

| Group | Title | Scope (from the MASVS home page) |
|---|---|---|
| MASVS-STORAGE | Storage | Secure storage of sensitive data on a device (data-at-rest). |
| MASVS-CRYPTO | Cryptography | Cryptographic functionality used to protect sensitive data. |
| MASVS-AUTH | Authentication and Authorization | Authentication and authorization mechanisms used by the mobile app. |
| MASVS-NETWORK | Network Communication | Secure network communication between the mobile app and remote endpoints (data-in-transit). |
| MASVS-PLATFORM | Platform Interaction | Secure interaction with the underlying mobile platform and other installed apps. |
| MASVS-CODE | Code Quality | Security best practices for data processing and keeping the app up-to-date. |
| MASVS-RESILIENCE | Resilience Against Reverse Engineering and Tampering | Resilience to reverse engineering and tampering attempts. |
| MASVS-PRIVACY | Privacy | Privacy controls to protect user privacy. |

### Controls

| Control ID | Statement |
|---|---|
| MASVS-STORAGE-1 | The app securely stores sensitive data. |
| MASVS-STORAGE-2 | The app prevents leakage of sensitive data. |
| MASVS-CRYPTO-1 | The app employs current strong cryptography and uses it according to industry best practices. |
| MASVS-CRYPTO-2 | The app performs key management according to industry best practices. |
| MASVS-AUTH-1 | The app uses secure authentication and authorization protocols and follows the relevant best practices. |
| MASVS-AUTH-2 | The app performs local authentication securely according to the platform best practices. |
| MASVS-AUTH-3 | The app secures sensitive operations with additional authentication. |
| MASVS-NETWORK-1 | The app secures all network traffic according to the current best practices. |
| MASVS-NETWORK-2 | The app performs identity pinning for all remote endpoints under the developer's control. |
| MASVS-PLATFORM-1 | The app uses IPC mechanisms securely. |
| MASVS-PLATFORM-2 | The app uses WebViews securely. |
| MASVS-PLATFORM-3 | The app uses the user interface securely. |
| MASVS-CODE-1 | The app requires an up-to-date platform version. |
| MASVS-CODE-2 | The app has a mechanism for enforcing app updates. |
| MASVS-CODE-3 | The app only uses software components without known vulnerabilities. |
| MASVS-CODE-4 | The app validates and sanitizes all untrusted inputs. |
| MASVS-RESILIENCE-1 | The app validates the integrity of the platform. |
| MASVS-RESILIENCE-2 | The app implements anti-tampering mechanisms. |
| MASVS-RESILIENCE-3 | The app implements anti-static analysis mechanisms. |
| MASVS-RESILIENCE-4 | The app implements anti-dynamic analysis techniques. |
| MASVS-PRIVACY-1 | The app minimizes access to sensitive data and resources. |
| MASVS-PRIVACY-2 | The app prevents identification of the user. |
| MASVS-PRIVACY-3 | The app is transparent about data collection and usage. |
| MASVS-PRIVACY-4 | The app offers user control over their data. |

## CWE Top 25 Most Dangerous Software Weaknesses

- Edition in force: 2025 CWE Top 25 (the list presented on https://cwe.mitre.org/top25/ on the survey date).
- Publication date: 2025-12-11 (CWE news: "2025 'CWE Top 25' Now Available!", December 11, 2025; list page last updated December 15, 2025).
- Newer edition: no 2026 list was published on the survey date (https://cwe.mitre.org/top25/archive/2026/2026_cwe_top25.html returns 404 and the 2026 CWE news has no announcement). The list is yearly and the 2025 edition was published in December 2025, so re-check the page before each release of the plugin.
- Official URLs read:
  - https://cwe.mitre.org/top25/
  - https://cwe.mitre.org/top25/archive/2025/2025_cwe_top25.html
  - https://cwe.mitre.org/top25/archive/
  - https://cwe.mitre.org/news/archives/news2025.html and https://cwe.mitre.org/news/archives/news2026.html
- Identifier format: `CWE-<number>`, for example `CWE-79`. The rank is specific to the 2025 edition; the CWE ID and name are stable.

| Rank | CWE ID | Name |
|---|---|---|
| 1 | CWE-79 | Improper Neutralization of Input During Web Page Generation ('Cross-site Scripting') |
| 2 | CWE-89 | Improper Neutralization of Special Elements used in an SQL Command ('SQL Injection') |
| 3 | CWE-352 | Cross-Site Request Forgery (CSRF) |
| 4 | CWE-862 | Missing Authorization |
| 5 | CWE-787 | Out-of-bounds Write |
| 6 | CWE-22 | Improper Limitation of a Pathname to a Restricted Directory ('Path Traversal') |
| 7 | CWE-416 | Use After Free |
| 8 | CWE-125 | Out-of-bounds Read |
| 9 | CWE-78 | Improper Neutralization of Special Elements used in an OS Command ('OS Command Injection') |
| 10 | CWE-94 | Improper Control of Generation of Code ('Code Injection') |
| 11 | CWE-120 | Buffer Copy without Checking Size of Input ('Classic Buffer Overflow') |
| 12 | CWE-434 | Unrestricted Upload of File with Dangerous Type |
| 13 | CWE-476 | NULL Pointer Dereference |
| 14 | CWE-121 | Stack-based Buffer Overflow |
| 15 | CWE-502 | Deserialization of Untrusted Data |
| 16 | CWE-122 | Heap-based Buffer Overflow |
| 17 | CWE-863 | Incorrect Authorization |
| 18 | CWE-20 | Improper Input Validation |
| 19 | CWE-284 | Improper Access Control |
| 20 | CWE-200 | Exposure of Sensitive Information to an Unauthorized Actor |
| 21 | CWE-306 | Missing Authentication for Critical Function |
| 22 | CWE-918 | Server-Side Request Forgery (SSRF) |
| 23 | CWE-77 | Improper Neutralization of Special Elements used in a Command ('Command Injection') |
| 24 | CWE-639 | Authorization Bypass Through User-Controlled Key |
| 25 | CWE-770 | Allocation of Resources Without Limits or Throttling |

Note: the 2025 page marks the rank change versus 2024 as N/A for CWE-120, CWE-121, CWE-122, CWE-284.

## NIST SSDF (SP 800-218)

- Version in force: NIST SP 800-218, Secure Software Development Framework (SSDF) Version 1.1: Recommendations for Mitigating the Risk of Software Vulnerabilities (final).
- Publication date: February 2022 (document history: "02/03/22: SP 800-218 (Final)").
- Draft: NIST SP 800-218 Rev. 1 (Initial Public Draft), SSDF Version 1.2, published December 17, 2025 (comment period closed January 30, 2026), https://csrc.nist.gov/pubs/sp/800/218/r1/ipd. It is not final on the survey date; do not cite identifiers from it.
- Official URLs read:
  - https://csrc.nist.gov/pubs/sp/800/218/final
  - https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-218.pdf
  - https://csrc.nist.gov/files/pubs/sp/800/218/final/docs/nist.sp.800-218.ssdf-table.xlsx ("SP 800-218 Table in Excel")
  - https://csrc.nist.gov/projects/ssdf
- Identifier format: practice group `PO`, `PS`, `PW`, `RV`; practice `<group>.<n>`, for example `PO.1`; task `<practice>.<n>`, for example `PO.1.1`.

### Practice groups

| ID | Title |
|---|---|
| PO | Prepare the Organization |
| PS | Protect the Software |
| PW | Produce Well-Secured Software |
| RV | Respond to Vulnerabilities |

### Practices

| ID | Title | Task IDs |
|---|---|---|
| PO.1 | Define Security Requirements for Software Development | PO.1.1, PO.1.2, PO.1.3 |
| PO.2 | Implement Roles and Responsibilities | PO.2.1, PO.2.2, PO.2.3 |
| PO.3 | Implement Supporting Toolchains | PO.3.1, PO.3.2, PO.3.3 |
| PO.4 | Define and Use Criteria for Software Security Checks | PO.4.1, PO.4.2 |
| PO.5 | Implement and Maintain Secure Environments for Software Development | PO.5.1, PO.5.2 |
| PS.1 | Protect All Forms of Code from Unauthorized Access and Tampering | PS.1.1 |
| PS.2 | Provide a Mechanism for Verifying Software Release Integrity | PS.2.1 |
| PS.3 | Archive and Protect Each Software Release | PS.3.1, PS.3.2 |
| PW.1 | Design Software to Meet Security Requirements and Mitigate Security Risks | PW.1.1, PW.1.2, PW.1.3 |
| PW.2 | Review the Software Design to Verify Compliance with Security Requirements and Risk Information | PW.2.1 |
| PW.4 | Reuse Existing, Well-Secured Software When Feasible Instead of Duplicating Functionality | PW.4.1, PW.4.2, PW.4.4 |
| PW.5 | Create Source Code by Adhering to Secure Coding Practices | PW.5.1 |
| PW.6 | Configure the Compilation, Interpreter, and Build Processes to Improve Executable Security | PW.6.1, PW.6.2 |
| PW.7 | Review and/or Analyze Human-Readable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements | PW.7.1, PW.7.2 |
| PW.8 | Test Executable Code to Identify Vulnerabilities and Verify Compliance with Security Requirements | PW.8.1, PW.8.2 |
| PW.9 | Configure Software to Have Secure Settings by Default | PW.9.1, PW.9.2 |
| RV.1 | Identify and Confirm Vulnerabilities on an Ongoing Basis | RV.1.1, RV.1.2, RV.1.3 |
| RV.2 | Assess, Prioritize, and Remediate Vulnerabilities | RV.2.1, RV.2.2 |
| RV.3 | Analyze Vulnerabilities to Identify Their Root Causes | RV.3.1, RV.3.2, RV.3.3, RV.3.4 |

Notes:

- There is no PW.3 in Version 1.1. The publication lists it as "Verify Third-Party Software Complies with Security Requirements (PW.3): Moved to PW.4". The retired identifiers are PW.3, PW.3.1, PW.3.2, PW.4.3 and PW.5.2 (and PW.4.5, shown as "Moved to PW.4.1 and PW.4.4"); do not cite them.
- The PW practices therefore run PW.1, PW.2, PW.4, PW.5, PW.6, PW.7, PW.8, PW.9 (8 practices), and the PW.4 tasks are PW.4.1, PW.4.2, PW.4.4.
- Task texts are not listed here; read them from the publication before quoting a task.
