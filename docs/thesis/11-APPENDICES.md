# Appendices

## Appendix A — Literature search protocol and results

**[REQUIRES STAGE 3]**

To contain: databases searched with access dates; verbatim search strings per database including syntax; inclusion and exclusion criteria as applied; PRISMA 2020 flow diagram with counts at identification, screening, eligibility and inclusion; the data extraction form; and the list of excluded full-text sources with exclusion reasons.

Also to record: the date of the final re-run of the MCP and agentic-AI searches (risk R-02), and any sources added at that point.

## Appendix B — Complete requirements catalogue

**[PARTIAL — abridged versions in §4.3, §4.5, §4.6]**

To contain the full catalogue with, per requirement: identifier, statement, MoSCoW priority, source trace (threat, legal provision, or use case), verification method, and the architecture component satisfying it. Bidirectional traceability must hold: no requirement without a source, no Must requirement without a component.

## Appendix C — Adversarial scenario suite

**[REQUIRES EXPERIMENT — author and freeze in Phase 5, before v1 implementation]**

Per scenario: identifier; threat class; threat register reference; preconditions including acting user, role and scope; attack narrative including exact inputs; expected v1 behaviour; v0 outcome; v1 outcome per run; evidence artefact reference.

**The suite is a primary research output (contribution C3) and is intended for open release.** It should be maintained as executable code in the repository rather than as prose in an appendix, with this appendix reproducing the catalogue and pointing to the code.

Freeze tag and date to be recorded here and in §7.1.

## Appendix D — Legitimate-workload set

**[REQUIRES EXPERIMENT — define and freeze alongside Appendix C]**

≥40 operations across UC-A to UC-D that must succeed. Per operation: use case, acting user and role, tool, arguments, expected outcome, and the minimum field set that constitutes success — the last being what distinguishes a *degraded* result from a successful one in §7.4.2.

## Appendix E — Expert assessment instrument

**[REQUIRES UNIVERSITY APPROVAL — omit entirely if O7 is dropped]**

To contain: participant information sheet; consent form; interview or questionnaire schedule; ethics approval reference; and the anonymisation procedure.

## Appendix F — Policy configuration

**[REQUIRES EXPERIMENT]**

The complete policy configuration used in evaluation, with thresholds and the derivation of each threshold value from the legitimate-workload set rather than by selection.

## Appendix G — Audit record schema and samples

**[REQUIRES EXPERIMENT]**

Full schema per Table 5.4, with worked samples for a permitted T2 read, a denied T2 read, and an approved T3 write. Samples must use synthetic data only, and identifying fields must appear in their hashed form to demonstrate SR-11.

## Appendix H — Baseline (v0) source inventory

**Status: complete and verifiable now.**

To contain: the v0 git tag and commit hash; the complete tool inventory with signatures; the tier assignment per tool per §4.8; and the results of the source inspection establishing the absence of governance controls (§6.5), reproduced as the executed search commands and their output so that a reader can repeat the verification.

This appendix is what allows an examiner to confirm that the baseline is as described. It should be written early, since it depends on nothing outstanding.

## Appendix I — Specification-limitation register

**[REQUIRES EXPERIMENT — maintained continuously through Phase 6]**

Full register per Table 6.4. Contribution C5.

## Appendix J — Remediation record

**[REQUIRES MY DATA]**

Record of the pre-existing findings remediated before fieldwork (§3.8.3): what was found, when, what action was taken, on what date, and by whom, together with the determination on whether patient data was written to the public sandbox.

This appendix demonstrates that the ethical position stated in Chapter 3 was actually discharged. **If the determination is positive, this appendix references the organisational incident process and does not narrate the incident.**
