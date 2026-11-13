# Chapter 8 — Discussion

> **CHAPTER STATUS: CONDITIONAL DRAFT.** Sections analysing results (§8.1, §8.3) cannot be written until Chapter 7 is executed and are structured here only. Sections that are argumentative rather than empirical — the comparison with existing approaches, the transferability analysis, the limitations — are drafted substantively, since they depend on the design rather than on the data.

---

## 8.1 Answering the research questions

**[REQUIRES EXPERIMENT for RQ3–RQ5. Structure defined; conclusions await data.]**

**Table 8.1 — Research questions and the evidence answering them**

| RQ | Question | Evidence | Answer |
|---|---|---|---|
| RQ1 | Threat classes at the boundary | Threat register (§4.7), ≥20 threats mapped to external taxonomies | §8.2 — answerable now |
| RQ2 | Required architectural components | Reference architecture (Ch. 5), eight components traced to requirements | §8.2 — answerable now |
| RQ3 | Implementability within the protocol | Coverage measurement; specification-limitation register | [REQUIRES EXPERIMENT] |
| RQ4 | Control effectiveness | Adversarial suite, v0 versus v1 | [REQUIRES EXPERIMENT] |
| RQ5 | Operational cost | Latency; false-positive rate | [REQUIRES EXPERIMENT] |
| RQ6 | Transferability | Analytical generalisation (§8.5); expert input if O7 proceeds | §8.5 — partially answerable now |

## 8.2 Findings answerable from design and inspection

Two findings do not depend on Chapter 7 and can be stated now.

### 8.2.1 The threat surface is distinct, not merely an instance of API risk

The threat register (§4.7) identifies twenty threats, of which the majority have direct counterparts in conventional API security. Three do not, and they cluster around a single property: **the caller's intent is rewritable by the data it receives.**

TH-09 is the clearest case. An instruction embedded in a counsellor's free-text call remark is authored by a legitimate user, stored in a legitimate field, retrieved by a legitimately authorised query, and transmitted correctly over an encrypted channel. Every conventional control is satisfied and the attack still succeeds, because the recipient cannot distinguish data from instruction. There is no conventional analogue: a fixed application does not change behaviour because a database field contains persuasive text.

This is the substantive answer to the anticipated challenge that the work restates ordinary API security for a new client type. It does not, and the register demonstrates where the difference lies.

### 8.2.2 Security attention does not produce these controls

An unplanned but instructive finding emerges from the baseline analysis (§6.4).

The baseline's author addressed SSRF and path traversal with a strict allow-list, refused off-host requests, handled credentials through the environment rather than source, hardened the container to a non-root user, excluded secrets from the image, surfaced structured errors rather than raw bodies, and documented the reasoning in a changelog. This is not a careless implementation.

And it contains no authorisation layer, no audit, no identity propagation, no minimisation, and no injection control.

The gap therefore does not arise from inattention. It arises because **the prevailing framing of "MCP server security" comprises transport security, credential hygiene and input validation** — the security model of a conventional API client, correctly applied to a client that is not conventional. The controls this thesis specifies are absent not because they were considered and rejected, but because the framing does not surface them.

This finding is available only because the baseline was built independently of the research, by someone acting in good faith, and is inspectable. It could not be obtained from a constructed control. It is offered as a contribution in its own right and as the strongest available evidence for the problem statement in §1.6.

## 8.3 Findings from evaluation

**[REQUIRES EXPERIMENT — §8.3.1 effectiveness; §8.3.2 cost and the trade-off; §8.3.3 what the protocol prevented; §8.3.4 failures and what they reveal.]**

**Guidance recorded in advance, to constrain the writing of this section after the data is seen:** interpret the v1 column and the failures, not the v0-to-v1 delta. A large delta is guaranteed by construction — the baseline has no controls — and presenting it as the headline result would be misleading. What is informative is where v1 held, where it did not, and what the cost was.

## 8.4 Comparison with existing approaches

**Table 8.2 — Comparison**

| Property | Conventional gateway | SMART on FHIR | MCP as specified | This architecture |
|---|---|---|---|---|
| Per-user authorisation | Partial | **Yes** | No | Yes |
| Client behaviour assumed | Fixed | Fixed, registered, reviewed | Unconstrained | **Non-deterministic** |
| Authorisation granularity | Route | Resource type and interaction | Session | **Tool, scope and purpose** |
| Response-side minimisation | No | No | No | **Yes** |
| Data/instruction separation | Not applicable | Not applicable | No | **Yes** |
| Human approval for consequential action | No | No | No | **Yes** |
| Multi-backend heterogeneity | Yes | FHIR only | Yes | Yes |
| Audit semantic completeness | Partial | Backend `AuditEvent` | None | **Acting user, agent, purpose, rule** |

### 8.4.1 Why SMART on FHIR is not sufficient

The question an examiner will ask, and the one this thesis must answer directly rather than by assertion.

SMART on FHIR solves delegated user authorisation for FHIR applications, and solves it well. It is not sufficient here for four reasons, each of which must be verified against the specification rather than assumed:

1. **It authorises a registered application whose behaviour is fixed and reviewable.** The trust model presumes an app that was inspected, whose code determines its behaviour. An agent's behaviour is determined at runtime by text.
2. **Scopes are resource-granular, not task-granular.** A `patient/Observation.read` scope permits reading observations. It cannot express that *this* task required two observations and not four hundred. The minimisation problem is outside its expressive range.
3. **It addresses FHIR only.** The heterogeneous case — DHIS2 aggregate, DHIS2 tracker, FHIR clinical, OCL terminology, under one governance regime — is unaddressed, and heterogeneity is the normal condition in the settings this thesis concerns.
4. **It has no model of instruction-bearing data.** Nothing in SMART addresses content returned by an authorised request influencing subsequent behaviour, because for a fixed application the question does not arise.

**The honest qualification:** where the backend is FHIR alone and the client is a reviewed application, SMART on FHIR is the correct solution and this architecture adds cost without benefit. The architecture's value is specific to the agent case and to heterogeneous backends. Claiming otherwise would overstate it.

### 8.4.2 Relation to zero trust

The architecture applies NIST SP 800-207's decomposition and extends it in one respect. Zero trust presumes a subject whose intent, once authenticated and authorised, remains stable for the duration of a request. An agent's does not: the data returned by an authorised request can alter what the subject attempts next.

The extension is that **per-request evaluation must extend to the response**, not only the request. This is the architectural argument for the response gate (§5.7) and, if it survives the evaluation, is the thesis's most transferable idea — it applies to any zero-trust deployment serving agentic subjects, not only in health.

## 8.5 Transferability (RQ6)

Claimed as **analytical** generalisation (Yin, 2018), never statistical. The study examines one implementation; it cannot support claims about a population.

The architecture's transferability rests on a structural condition rather than on similarity of setting:

> **It is transferable to any deployment whose backends expose a per-user authorisation model and an audit facility that the mediation layer can preserve. It degrades where the backend has no per-user authorisation model to preserve.**

This condition is satisfied by DHIS2, by FHIR servers implementing SMART, and by most modern health information systems. It is **not** satisfied by legacy systems exposing a single shared credential with no user model — and in those cases the mediation layer must originate authorisation rather than preserve it, which is a materially weaker position, since the layer becomes the sole authority with no backend to reconcile against.

Three further boundary conditions:

- **Terminology-like backends (T0)** — public, read-only, no personal data — gain little from the authorisation machinery, and are included for their injection-vector role rather than as governance subjects.
- **Resource constraints.** The added latency (§7.3) and the operational burden of maintaining minimisation profiles and policy configuration are real costs. In settings without dedicated technical staff, the maintenance burden may exceed capacity — a limitation that applies with particular force to the low-resource settings this thesis addresses, and which §9.6 identifies as future work.
- **Protocol dependence.** Findings are bounded to the specification revision used (§7.1).

## 8.6 Limitations

Beyond those in §1.11.

**The purpose declaration originates on the untrusted side.** Minimisation is evaluated against a declared task purpose supplied by the agent. §5.5 mitigates this by making purpose narrowing-only — a false declaration cannot obtain more than the user's baseline authority — but it can obtain *less specific* minimisation than intended, and a sophisticated attacker could declare a purpose whose profile is broad. This is a genuine weakness of the design and is stated as one.

**Provenance tagging may be advisory.** If the protocol does not oblige a client to respect response metadata (§6.7), the injection defence depends on client cooperation. A malicious or non-conforming client could disregard it. **[REQUIRES EXPERIMENT — determine and report this. If tagging is advisory, the defence protects against induced misbehaviour by a cooperating client, not against a hostile one, and the claim must be narrowed accordingly.]**

**Scope reproduction may diverge from backend truth.** Where per-user token exchange is unavailable (§5.6), the layer reproduces backend authorisation logic. Any divergence is a security gap, and divergence is likely under backend configuration change.

**Adversarial evaluation is bounded by imagination.** The suite tests what its author conceived. Independent review (§7.2.4) partially mitigates this and does not eliminate it. **No claim of absence of vulnerability is made.**

**Synthetic data limits ecological validity**, most acutely for indirect injection: real clinical free text — mixed-language, abbreviated, idiosyncratic — differs from constructed test content in ways that may matter to a defence operating on structure. Evaluation against authentic (de-identified, consented) free text is identified as future work.

**Single researcher, single site, single implementation.** The builder is the evaluator; §3.6.3's controls reduce but do not remove this.

**Model dependence.** Every agent-behaviour result is conditioned on one model version at one date. A different or later model may behave differently against identical scenarios.

## 8.7 Implications

**For implementers.** The tool risk tiering (§4.8) is derivable by inspection of any MCP server's tool inventory and is the lowest-effort, highest-value first step: it requires no new code, converts an undifferentiated surface into a policy input, and immediately identifies which tools warrant approval gating.

**For protocol development.** The specification-limitation register (§6.7, §7.5) states which controls could not be enforced and why. **[REQUIRES EXPERIMENT — this is the section most directly useful to protocol maintainers and should be written for that audience.]**

**For health system operators.** The most consequential control in this thesis requires no software: a scoped, least-privilege service account instead of a superuser credential (SR-04, TH-05). It is a configuration change that removes an entire threat class, and it should be stated plainly, because operators reading a thesis about architecture may miss that the highest-value action is available to them today.

**For regulators and data protection officers.** The audit delta (§7.6) defines what agent-mediated access must record for accountability to be reconstructible, and gives a concrete field list against which a deployment can be assessed.

## 8.8 Reflection on the research approach

The availability of a genuine baseline shaped this research more than any other factor. It supplied a problem statement grounded in something inspectable rather than hypothesised, a control condition that is not a strawman, and — in §8.2.2 — a finding that could not have been obtained any other way.

It also created the risk the methodology chapter works hardest to control: the researcher built the baseline, identified its deficiencies, designed the remedy, and evaluated it. §3.6.3's measures — external threat taxonomies, a frozen suite predating implementation, independent adversarial review — reduce that circularity. They do not eliminate it, and a reader should weigh the findings accordingly.
