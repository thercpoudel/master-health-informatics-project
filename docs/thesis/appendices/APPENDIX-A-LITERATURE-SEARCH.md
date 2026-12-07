# Appendix A — Literature Search Protocol and Log

**Executed:** 18 November 2026 · **Review design:** structured narrative review (§2.1.2) · **Search tool:** web search over scholarly indexes and publisher sites; specification pages read directly. Institutional databases (Scopus, Web of Science) were not available.

Each row records the query **verbatim**, what it located, and what was included. "Included" means cited in Chapter 2 and listed in Chapter 10. Identity of every included source (title, authors or first author, year, identifier) was confirmed from the returned records; details still to be checked against the full text are flagged `[VERIFY]` in Chapter 10.

## A.1 Block B1 — MCP specification, security and measurement (executed first)

| # | Query | Located | Included |
|---|---|---|---|
| 1 | `Model Context Protocol specification revision 2025-11-25 authorization` | Official 2025-11-25 authorization page; secondary commentary | MCP 2025-11-25 |
| 2 | `Model Context Protocol security threats survey arXiv Hou 2025 landscape` | arXiv:2503.23278; arXiv:2512.08290 | Hou et al. (2025) |
| 3 | `MCP safety audit Radosevich Halloran arXiv 2025` | arXiv:2504.03767 | Radosevich & Halloran (2025) |
| 4 | `Model Context Protocol healthcare FHIR MCP server security study 2025` | arXiv:2506.13538; 2603.07473; 2605.22333; 2508.13220; 2509.24272; one vendor blog (excluded). **No health-specific MCP security study found** | Hasan et al. (2025) |
| 5 | `"Caller Identity Confusion" MCP-Based AI Systems arXiv 2603.07473` | arXiv:2603.07473 | Huang et al. (2026) |
| 6 | `"A First Measurement Study on Authentication Security in Real-World Remote MCP Servers"` | arXiv:2605.22333; arXiv:2608.00150 (not included — overlapping scope) | Zhou et al. (2026) |
| 7 | `modelcontextprotocol.io specification latest version 2026 changelog` | Official 2026-07-28 announcement and changelog | MCP 2026-07-28 |
| 8 | `arXiv 2512.08290 SoK Model Context Protocol security safety` | arXiv:2512.08290 | Gaire et al. (2025) |
| 9 | Direct read: `blog.modelcontextprotocol.io/posts/2026-07-28/`, `…/specification/2026-07-28/changelog`, `…/basic/authorization`, `…/authorization/security-considerations` | Revision identifiers, Mcp-Method/Mcp-Name headers, RFC 8707, no-passthrough, confused-deputy text | (supports §2.3.4) |
| 10 | Local check: `mcp.types.LATEST_PROTOCOL_VERSION` in the pinned SDK | `mcp` 1.29.0 → `2025-11-25` | (fixes the revision cited in §2.3.1) |

## A.2 Block B2 — Prompt injection and agent defenses

| # | Query | Located | Included |
|---|---|---|---|
| 11 | `Greshake "Not what you've signed up for" indirect prompt injection AISec 2023` | AISec '23 pp. 79–90, DOI 10.1145/3605764.3623985 | Greshake et al. (2023) |
| 12 | `Willison 2022 "prompt injection" coined blog September 2022 Perez Ribeiro "Ignore previous prompt"` | Willison (2022-09-12); arXiv:2211.09527 | Willison (2022); Perez & Ribeiro (2022) |
| 13 | `CaMeL "Defeating Prompt Injections by Design" Debenedetti 2025 arXiv` | arXiv:2503.18813 | Debenedetti et al. (2025) |
| 14 | `AgentDojo benchmark prompt injection NeurIPS 2024 Debenedetti; InjecAgent Zhan ACL Findings 2024` | arXiv:2406.13352; InjecAgent; benchmark critique arXiv:2510.05244 (not included). Venues **not** confirmed | Debenedetti et al. (2024); Zhan et al. (2024) |

## A.3 Block B3 — Runtime enforcement and authorization for agents (executed with B1)

| # | Query | Located | Included |
|---|---|---|---|
| 15 | `Progent programmable privilege control LLM agents arXiv 2025 policy enforcement tool calls` | arXiv:2504.11703 | Shi et al. (2025) |
| 16 | `MCP gateway policy enforcement least privilege audit academic paper 2025 2026 "MCP Guardian" OR "MCP-Guard" OR "AgentSpec"` | *Electronics* 15(13):2829; arXiv:2511.20920; arXiv:2604.16870 (not included); a non-peer-reviewed working paper and vendor blogs (excluded). "MCP Guardian"/"MCP-Guard" **not found** under those names | Wang, Zhu & Li (2026); Errico et al. (2025) |
| 17 | `"Runtime Policy Enforcement for MCP-Based LLM Agents" Electronics 2026 authors doi 10.3390` | DOI 10.3390/electronics15132829; authors; dates. Publisher page returned HTTP 403 — **full text not read**; claims limited to the abstract | (confirms #16) |
| 18 | `LLM agent FHIR electronic health record access control consent governance agentic AI patient-level authorization 2025` | Mostly vendor guidance (excluded); arXiv:2606.03518; arXiv:2507.12261 (not included) | — |
| 19 | `arXiv 2511.20920 "Securing the Model Context Protocol" Risks Controls Governance authors` | Authors confirmed | (confirms #16) |
| 20 | `arXiv 2606.03518 "Overlaying Governance" Compositional Authorization Framework Delegation Scope Agentic AI` | Ibrahim & Li (2026) | Ibrahim & Li (2026) |
| 21 | `AgentSpec customizable runtime enforcement safe reliable LLM agents Wang ICSE 2026 arXiv 2503.18666` | arXiv:2503.18666; venue not confirmed | Wang, Poskitt & Sun (2026) |

## A.4 Block B4 — LLMs and agents in health

| # | Query | Located | Included |
|---|---|---|---|
| 22 | `arXiv 2510.02325 "Agentic-AI Healthcare" Multilingual Privacy-First Framework MCP Agents authors` | Shehab (2025); arXiv:2512.05365 (MCP-AI, not included — to screen) | Shehab (2025) |
| 23 | `MedAgentBench Jiang NEJM AI 2025 virtual EHR environment FHIR LLM agents` | arXiv:2501.14654; Stanford HAI release | Jiang et al. (2025) |
| 24 | `Thirunavukarasu "Large language models in medicine" Nature Medicine 2023 29 1930; Singhal "Large language models encode clinical knowledge" Nature 2023` | Both confirmed with DOIs | Thirunavukarasu et al. (2023); Singhal et al. (2023) |
| 25 | `Yao ReAct synergizing reasoning and acting ICLR 2023; Schick Toolformer NeurIPS 2023` | arXiv:2210.03629; Toolformer **not** returned | Yao et al. (2023); Schick et al. (2023) — venue to verify |
| 26 | `"LLM on FHIR" Schmiedmayer 2024 demystifying health records patients; FHIR-AgentBench` | arXiv:2402.01711; FHIR-AgentBench not found | Schmiedmayer et al. (2024) |

## A.5 Block B5 — Interoperability, DHIS2, FHIR, Nepal

| # | Query | Located | Included |
|---|---|---|---|
| 27 | `Dehnavieh "District Health Information System (DHIS2): A literature review and meta-synthesis" Health Information Management Journal 2019` | HIMJ 48(2):62–75 | Dehnavieh et al. (2019) |
| 28 | `Byrne Sæbø "Routine use of DHIS2 data: a scoping review" BMC Health Services Research 2022` | DOI 10.1186/s12913-022-08598-8 | Byrne & Sæbø (2022) |
| 29 | `Ayaz "The Fast Health Interoperability Resources (FHIR) Standard: Systematic Literature Review" JMIR Medical Informatics 2021` | 9(7):e21929; correction e32869 | Ayaz et al. (2021) |
| 30 | `Lehne "Why digital medicine depends on interoperability" npj Digital Medicine 2019 levels of interoperability` | npj Digit Med 2:79 | Lehne et al. (2019) |
| 31 | `Nepal HMIS DHIS2 adoption Ministry of Health and Population Integrated Health Information Management Section peer-reviewed study` | PLOS GPH e0002890 (Gandaki); PLOS ONE 0298101 (Lumbini); conference abstract (excluded); UNICEF/HERD reports (excluded) | Bhatt et al. (2024); Lumbini desk review (2024) |
| 32 | `Nepal National e-Health Strategy 2017 Ministry of Health and Population interoperability standards` | MoHP PDF; OpenHIE wiki pages (excluded as secondary) | MoHP (2017) |
| 33 | `SMART App Launch Implementation Guide current version 2.2.0 hl7.org/fhir/smart-app-launch STU` | v2.2.0 (STU 2.2) | HL7 (2023b) |
| 34 | `FHIR R5 5.0.0 publication date March 2023 hl7.org/fhir/R5` | Date from secondary sources only | HL7 (2023a) — date to verify |

## A.6 Blocks B6–B7 — Health cybersecurity, frameworks, law

| # | Query | Located | Included |
|---|---|---|---|
| 35 | `Argaw "Cybersecurity of Hospitals: discussing the challenges and working towards mitigating the risks" BMC Medical Informatics and Decision Making 2020` | BMC MIDM 20:146 | Argaw et al. (2020) |
| 36 | `inappropriate access electronic health records insider snooping study audit logs peer-reviewed` | PMC3128412; PMC5977720; trade press (excluded) | Boxwala et al. (2011); AMIA 2017 audit-rules paper |
| 37 | `OWASP Top 10 for LLM Applications 2025 version LLM01 prompt injection LLM06 excessive agency list` | 2025 numbering (secondary sources) | OWASP (2024) |
| 38 | `OWASP Top 10 for LLM Applications 2026 edition released genai.owasp.org` | 2026 edition, Aug 2026 | OWASP (2026) |
| 39 | `Nepal Individual Privacy Act 2075 lawcommission.gov.np health information section English text` | **Only secondary summaries; official text not retrieved; section numbers inconsistent** | Not cited for specific provisions — marker retained |

## A.7 Not yet executed

- Institutional-database (Scopus / Web of Science / PubMed advanced) searches for B5 and B6, to test coverage of the health-informatics literature. Suggested strings:
  - `("DHIS2" OR "District Health Information Software") AND (security OR privacy OR "access control" OR interoperability)`
  - `("health information system*" OR HMIS) AND (cybersecurity OR "data protection") AND ("low-income" OR "low- and middle-income" OR LMIC OR Nepal)`
  - `(FHIR) AND (Consent) AND (enforcement OR "access control" OR authorization)`
- Retrieval of the official Nepal Law Commission texts (Individual Privacy Act 2075; Electronic Transactions Act 2063).
- Full-text reading of Wang, Zhu & Li (2026) (publisher blocked automated access) to confirm what it does and does not enforce; this paper is the closest prior work and the §2.4.4 comparison depends on it.
- Re-run of B1 and B3 before submission.
