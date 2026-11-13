# Chapter 9 — Conclusion and Future Work

> **CHAPTER STATUS: CONDITIONAL DRAFT.** §9.2 requires Chapter 7. The remainder depends on the design and is drafted substantively.

---

## 9.1 Summary of the research

This research addressed a problem that arose from the success of a piece of engineering rather than from its failure.

Model Context Protocol made it inexpensive to connect a language model to a health information system. The candidate's own implementation demonstrates the point: sixty-one tools spanning a national HMIS, a clinical FHIR server and a national terminology service, built by one person in roughly 3,500 lines of Python, installable in minutes. That capability is genuinely valuable, and the systems it reaches — DHIS2, FHIR, OCL — carry a substantial share of the world's public health data.

The security model did not follow. Source inspection of that implementation established that it contained no authorisation layer, no audit capture, no identity propagation, no consent evaluation and no data minimisation — while its deployed configuration authenticated with superuser credentials against a programme holding 19,699 real maternal-health records. The gap was not the product of inattention: the same implementation showed careful handling of SSRF, credentials and container hardening. It was the product of a framing in which MCP server security means transport security and input validation.

The research therefore asked how a mediation layer could preserve the authorisation, minimisation and accountability properties that health information systems already possess, when access is delegated to an agent — and what that preservation costs.

It proceeded by design science: characterising the threat surface against the real tool inventory (Ch. 4); designing a reference architecture with identity propagation, separated policy decision and enforcement, risk-tiered authorisation, a response gate performing minimisation and structural data-instruction separation, human approval gating, and semantically complete audit (Ch. 5); implementing that layer over the existing connectors (Ch. 6); and evaluating it against the frozen unhardened baseline using an adversarial suite authored before implementation began (Ch. 7).

## 9.2 Principal findings

**[REQUIRES EXPERIMENT — write only after Chapter 7. Findings must follow the evidence and must include the failures.]**

Two findings do not depend on the evaluation and can be stated:

**The threat surface is distinct.** Of twenty identified threats, most have conventional analogues; three do not, and all three follow from a single property — the caller's intent is rewritable by the data it receives. An instruction embedded in a clinical free-text field satisfies every conventional control and still succeeds. This is what distinguishes agent mediation from ordinary API integration, and it is why response-side control is architecturally necessary.

**Security attention alone does not produce these controls.** The baseline was built by an author who addressed SSRF, credential handling and container hardening, and who still built none of the controls specified here. The gap is one of framing, not of care. This finding was obtainable only because the baseline was independent, good-faith and inspectable.

## 9.3 Contributions

**Table 9.1 — Contributions and durability**

| # | Contribution | Type | Durability |
|---|---|---|---|
| **C1** | Threat characterisation of the AI-agent-to-health-system boundary, instantiated against a working sixty-one-tool implementation | Descriptive | Medium — threat classes outlast implementations |
| **C2** | Reference architecture for governed agent mediation, with the response gate and structural data/instruction separation as its distinctive elements | Exaptation (Gregor & Hevner, 2013) | Medium — principles outlast the protocol |
| **C3** | **Open, re-runnable adversarial evaluation suite for MCP-based health integrations** | Method / instrument | **High — reusable independently of protocol change** |
| **C4** | Comparative empirical evidence of effectiveness and operational cost against a genuine unhardened baseline | Empirical | High |
| **C5** | Specification-limitation register: controls not enforceable within the protocol as specified | Descriptive / critique | High — directly informs protocol development |

**Contribution statement.**

> This research contributes a threat characterisation of the AI-agent-to-health-system mediation boundary instantiated against a working implementation; a reference architecture for governed agent mediation that reconstructs authorisation, disclosure-bounding and accountability at that boundary; an open and re-runnable adversarial evaluation suite for Model Context Protocol health integrations; empirical evidence of both the effectiveness and the operational cost of the proposed controls, obtained by comparative evaluation against an unhardened baseline of the same system; and a register of controls that the protocol as specified does not permit to be enforced.

**On novelty.** The architecture is positioned as an exaptation: established controls extended to a domain where their existing formulations do not straightforwardly apply. The constituent mechanisms — policy decision points, scoped authorisation, minimisation, audit — are not new, and the thesis does not claim them as such. What is claimed is the extension, the instantiation and the evidence. **[TO VERIFY against the completed literature review. If work substantially addressing this gap is identified, the positioning moves onto C3, C4 and C5, which stand independently.]**

## 9.4 Practical implications

**The highest-value action requires no software.** Replacing a superuser service credential with a scoped, least-privilege account removes an entire threat class (TH-05) and takes minutes. Any organisation running an MCP server against a health system should do this before reading further.

**Tool risk tiering is the cheapest useful architectural step.** The T0–T3 partition (§4.8) is derivable by inspection of any tool inventory, requires no new code, and immediately identifies which operations warrant approval gating.

**Audit at the mediation layer, not only the backend.** Backend audit cannot record which human, through which agent, pursuing what purpose, caused an access, or under what rule it was permitted. Only the mediation layer can, and for a non-deterministic actor that is precisely the information accountability requires.

**Minimisation needs an enforcement point.** `Patient/$everything` returning a complete record for a task needing four fields is not a misconfiguration; it is the absence of any component responsible for the question. Regulatory minimisation requirements have no effect without one.

## 9.5 Limitations

Summarised from §1.11 and §8.6: a single implementation over three backends in one national context, generalising analytically rather than statistically; findings bounded to one protocol revision and one model version; adversarial evaluation demonstrating resistance to a tested set and never absence of vulnerability; a purpose declaration originating on the untrusted side of the boundary; possible advisory-only provenance tagging, which would narrow the injection claim to cooperating clients; possible divergence between reproduced and authoritative scope rules; synthetic data limiting ecological validity for indirect injection; no production deployment; and a researcher who is also the builder, with the mitigations in §3.6.3 reducing but not eliminating that circularity.

## 9.6 Future work

**Immediate extensions**

1. **Evaluation against authentic de-identified free text.** The indirect-injection defence is tested against constructed content; real clinical notes differ in ways that may matter to a structural defence. Requires ethics approval and a de-identification pipeline.
2. **Cross-model evaluation.** All agent-behaviour findings are conditioned on one model. Repeating the suite across models would establish which results are architectural and which are model-specific — and the architectural ones are the ones that matter.
3. **Per-user token exchange against DHIS2.** Determining what the platform supports would move identity propagation from layer-reproduced scope to backend-authoritative scope, closing the divergence risk in §8.6.
4. **A structured survey of published MCP health servers.** Would convert §1.10's claim that such servers are being built without these controls from an assertion into a finding. Achievable, requires no ethics approval, and is recommended as the highest-value adjacent study.

**Architectural extensions**

5. **Consent enforcement as a first-class component.** The studied ecosystem has a FHIR `Consent` profile and a tele-call consent CodeSystem, and enforces neither. Consent evaluation is present in this architecture as a precondition check; a full treatment — revocation propagation, scoped family access, temporal validity — is a study in itself.
6. **Cross-system identity resolution.** Linking a DHIS2 tracked entity to a FHIR Patient is the keystone integration in the studied ecosystem and is unbuilt. Its security dimension — an identity-resolution tool is a powerful re-identification capability and warrants its own tier — is unexamined.
7. **De-identified export paths.** Governed research export with k-anonymity thresholds and free-text identifier scanning, neither of which exists.
8. **Tamper-evident audit.** Hash chaining or append-only storage with cryptographic verification, designed here but likely deferred.

**Wider questions**

9. **Maintenance burden in low-resource settings.** Minimisation profiles and policy configuration require ongoing clinical and technical attention. Whether this is sustainable where the architecture is most needed is an empirical question this thesis raises and does not answer — and it may be the most consequential one.
10. **Protocol-level governance.** Several controls here are implemented above the protocol because the protocol does not provide for them. Whether they belong *in* the specification is a question for the standards process, and the limitation register (C5) is the contribution toward it.
11. **Agent-to-agent delegation.** This research assumes one agent acting for one human. Multi-agent systems, where one agent invokes another, break the delegation chain the architecture depends on, and are entirely unaddressed here.

## 9.7 Concluding remarks

The central observation of this research is that the difficulty in connecting AI agents to health systems is no longer technical. Connection is easy, and getting easier. What has not kept pace is the machinery for deciding whether a given connection should carry a given request, how much it should return, whether what it returns can redirect what happens next, and what record survives.

Health information systems already contain most of that machinery. DHIS2 knows which organisational units a user may see. FHIR servers can express scoped delegated authority. Both keep audit trails. The problem this thesis addressed is not that these properties are missing but that they do not survive the crossing into an agent's tool surface — and that a mediation layer built the way the ecosystem currently teaches will destroy them without any component reporting an error.

Whether the architecture proposed here preserves them adequately, and at an acceptable cost, is a question the evaluation answers. **[REQUIRES EXPERIMENT.]** What can be said without the evaluation is that the properties are worth preserving, that their loss is currently silent, and that silence is the most dangerous property of the present situation.
