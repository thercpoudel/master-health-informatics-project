# Appendix E — Expert Assessment Instrument

**Objective:** O7 (optional) · **Research question:** RQ6 · **Reported in:** §7.8

> **STATUS: DRAFT — NOT YET APPROVED FOR USE.**
>
> This instrument must not be administered to any participant before institutional ethics approval is obtained. Fields marked **To Be Completed** are filled at approval. If approval cannot be obtained within the schedule, Objective O7 is dropped as pre-designated in `01-INTRODUCTION.md` §1.8, and this appendix is removed with its absence stated in §1.9 and §8.6.
>
> **No responses have been collected. No participants have been approached.**

| Item | Value |
|---|---|
| Ethics approval reference | **To Be Completed** |
| Approval date | **To Be Completed** |
| Data controller | **To Be Completed** |
| Retention period | **To Be Completed** |
| Target participants | 3–5 |
| Estimated completion time | 25–30 minutes |
| Mode | Self-completed questionnaire, optionally followed by a short clarifying conversation |

---

## E.1 Purpose and standing of this instrument

The purpose is to obtain structured professional judgment on whether the proposed architecture addresses a problem practitioners recognize, and whether its controls would be deployable in a real health-system setting.

**What this instrument is not.** It is not a validation of the artifact, and the thesis will not describe it as one. Three to five respondents cannot validate an architecture. The results are reported as *indicative qualitative input from a small purposive panel*, and any finding drawn from them is stated with that limitation attached. The artifact's security properties are evaluated by the adversarial suite (§7.2), not by opinion.

---

## E.2 Participant information sheet

**Study title.** Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal.

**Researcher.** RC Poudel, **To Be Completed** (program, institution). Supervisor: **To Be Completed**.

**Why you have been approached.** You have professional experience in one or more of: health information systems implementation (DHIS2, HL7 FHIR, terminology services), health-sector information security, or clinical informatics practice. You have been approached for your professional judgment about a proposed software architecture.

**What participation involves.** Reading a short architecture summary (approximately four pages, provided separately) and completing this questionnaire. Approximately 25–30 minutes. You may optionally agree to a follow-up conversation of up to 20 minutes to clarify your written responses.

**What is being asked of you.** Your professional assessment of a proposed design. You are not asked about your employer, your organization's systems, your own security practices, or any patient or clinical information. Please do not include any of these in your answers.

**Voluntary participation.** Participation is entirely voluntary. You may decline to answer any question and may withdraw at any point up to **To Be Completed** without giving a reason and without consequence. After that date, responses will have been aggregated and individual withdrawal will no longer be possible.

**Confidentiality.** Responses are anonymized on receipt and identified only by a participant code. Reported material is limited to aggregated responses and short anonymized quotations. Neither you nor your organization will be named or made identifiable. Role descriptors used in reporting will be kept general (for example, "a health information systems implementer").

**Data handling.** Data is stored **To Be Completed** and retained until **To Be Completed**. No personal health information and no patient data is collected at any point.

**Risks and benefits.** No risks beyond those of ordinary professional discussion are anticipated. There is no payment. The findings will be shared with participants on request.

**Questions or concerns.** Researcher: **To Be Completed**. Supervisor: **To Be Completed**. Ethics committee: **To Be Completed**.

---

## E.3 Consent

Please confirm each statement.

| # | Statement | Yes | No |
|---|---|---|---|
| 1 | I have read and understood the participant information sheet | ☐ | ☐ |
| 2 | I have had the opportunity to ask questions | ☐ | ☐ |
| 3 | I understand that my participation is voluntary and that I may withdraw before the stated date without giving a reason | ☐ | ☐ |
| 4 | I understand that my responses will be anonymized, and that short anonymized quotations may be published | ☐ | ☐ |
| 5 | I understand that no information about patients, my employer's systems, or my organization's security posture is being sought | ☐ | ☐ |
| 6 | I consent to take part | ☐ | ☐ |
| 7 | *(Optional)* I consent to a follow-up conversation of up to 20 minutes | ☐ | ☐ |

Participant code (assigned by researcher): ____________  Date: ____________

---

## E.4 Section 1 — Respondent background

No identifying information. These items establish the range of expertise on the panel.

| # | Question | Response |
|---|---|---|
| 1.1 | Primary professional role (general descriptor) | |
| 1.2 | Years of experience in health information systems | ☐ <2 ☐ 2–5 ☐ 6–10 ☐ >10 |
| 1.3 | Which do you have direct working experience with? | ☐ DHIS2 ☐ HL7 FHIR ☐ Terminology services (OCL/SNOMED/ICD) ☐ Health-sector information security ☐ Clinical practice |
| 1.4 | Familiarity with the Model Context Protocol | ☐ None ☐ Aware of it ☐ Have read the specification ☐ Have built with it |
| 1.5 | Familiarity with LLM agents accessing operational systems | ☐ None ☐ Some ☐ Substantial |

---

## E.5 Section 2 — Problem recognition

Scale: 1 = strongly disagree · 2 = disagree · 3 = neither · 4 = agree · 5 = strongly agree · N/A = cannot judge

| # | Statement | 1 | 2 | 3 | 4 | 5 | N/A |
|---|---|---|---|---|---|---|---|
| 2.1 | The problem described — that per-user authorization, scoping and audit are lost when a health system is accessed through an AI agent — is a real problem, not a hypothetical one | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2.2 | In settings I am familiar with, integrations of this kind would typically use a single shared backend credential | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2.3 | The loss of the audit chain — being unable to determine which human caused a record to be read — would be treated as a serious concern | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2.4 | The risk that instructions embedded in clinical free text could influence an agent's behavior is credible | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 2.5 | Existing API security practice is sufficient to address these risks | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |

**2.6** Which of these four problems would concern you most in practice, and why? *(Authorization collapse · least privilege not expressible · unbounded disclosure · broken audit chain)*

---

## E.6 Section 3 — Architecture assessment

| # | Statement | 1 | 2 | 3 | 4 | 5 | N/A |
|---|---|---|---|---|---|---|---|
| 3.1 | The proposed components address the problems identified | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3.2 | The risk tiering of tools (probe / T0 / T1 / T2 / T3) is a reasonable basis for differentiated control | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3.3 | Requiring every authorization decision to resolve to an identified human is the right principle | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3.4 | The response gate — limiting returned data to what the declared task requires — is a necessary component rather than an optional refinement | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3.5 | Requiring explicit human approval before any write or delete is proportionate | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3.6 | The audit record described captures what an organization would need after an incident | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 3.7 | The architecture is missing a control I would consider important | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |

**3.8** If you agreed with 3.7, what is missing?

**3.9** Which single component would you expect to deliver the most benefit, and which the least?

---

## E.7 Section 4 — Deployability and operational cost

| # | Statement | 1 | 2 | 3 | 4 | 5 | N/A |
|---|---|---|---|---|---|---|---|
| 4.1 | An architecture of this kind could realistically be deployed in a low-resource national health system | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4.2 | The operational burden of maintaining the policy configuration would be manageable | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4.3 | Requiring human approval for writes would be accepted by front-line staff | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |
| 4.4 | Occasional blocking of legitimate work would be tolerated in exchange for these controls | ☐ | ☐ | ☐ | ☐ | ☐ | ☐ |

**4.5** What proportion of legitimate operations being blocked or returned incomplete would you consider the maximum acceptable in clinical use? ☐ 0% ☐ <1% ☐ <5% ☐ <10% ☐ Depends — please explain

**4.6** What added response time per request would be acceptable? ☐ <50 ms ☐ <200 ms ☐ <500 ms ☐ <1 s ☐ Depends — please explain

**4.7** What would be the greatest practical obstacle to adopting this in a setting you know?

---

## E.8 Section 5 — Limitations and risks

| # | Question | Response |
|---|---|---|
| 5.1 | The purpose of a request is declared by the calling agent, which the architecture treats as untrusted. The mitigation is that a declared purpose can only reduce what is returned, never increase it. Is that mitigation adequate? | |
| 5.2 | If provenance tagging of retrieved data is advisory rather than enforced by the protocol, the injection defense depends on the client honoring it. How significant is that dependency? | |
| 5.3 | Where a backend cannot accept a per-user credential, the mediation layer reproduces the backend's own access rules. What risks do you see in that arrangement? | |
| 5.4 | Is there a failure mode you would expect that the design does not appear to anticipate? | |

---

## E.9 Section 6 — Overall

**6.1** Overall assessment of the proposed architecture: ☐ Not viable ☐ Viable with major changes ☐ Viable with minor changes ☐ Viable as described

**6.2** If you were responsible for a national health information system and an AI-agent integration were proposed, would controls of this kind change your decision? ☐ Yes ☐ No ☐ Unsure — please explain

**6.3** Any other comment:

---

## E.10 Analysis procedure

Fixed in advance so that analysis is not shaped by the responses.

1. Ordinal items reported as frequency distributions. **No means are computed** — the panel is too small for a mean to be meaningful, and reporting one would imply a precision the design cannot support.
2. Free-text responses coded thematically; codes derived from the data, not imposed.
3. Reported as *indicative input from an expert panel of n = **To Be Collected***, never as validation.
4. Disagreement between respondents is reported, not averaged away.
5. Any respondent view contradicting the architecture's premises is reported in §8.6 as a limitation.
6. Minimum for reporting: **To Be Completed** responses. If fewer are received, the section reports the shortfall rather than the responses.
