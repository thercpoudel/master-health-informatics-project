# Supervisor Update — Email Draft

**Status:** Draft for the candidate's review before sending.
**Note:** Placeholders in square brackets must be completed before sending. Nothing in this email states a result, a date, or an achievement that is not verified in the project.

---

**To:** [Supervisor name and email]
**Subject:** Thesis progress update, questionnaire for review, and plan to present by end of November

---

Dear [Professor / Dr. Surname],

I am writing to give you a full update on my thesis, *Design and Evaluation of an MCP-Based Governance Framework for Secure AI-Agent Access to Interoperable Digital Health Systems in Nepal*, and to ask for your review of several documents and decisions.

**Thesis questionnaire for your review**

I have prepared two questionnaires and would value your comments on both.

The first is the expert assessment instrument for the optional objective O7. It is intended for three to five practitioners — health information systems implementers, health-sector security practitioners, and clinical informaticians — commenting on the proposed architecture. It collects no patient data and no information about participants' employers or their organizations' security posture. It is drafted and ready for ethics submission, and I would like to submit it this week so that approval, if granted, arrives in time to be usable.

The second is a short supervisor review questionnaire. It consolidates the decisions and institutional parameters I cannot proceed without, with my own recommendation given for each. Most items need only a one-word answer.

**Current implementation status**

The software baseline is complete, tested, and independently verifiable. It is a Model Context Protocol server exposing three independent connectors — DHIS2, HL7 FHIR R5, and Nepal's Open Concept Lab terminology service — through 61 registered tools across roughly 4,000 lines of Python. All 69 tests pass and the codebase is lint-clean, with continuous integration configured.

The baseline also demonstrably lacks every governance control my thesis proposes: no authorization layer, no policy decision point, no identity propagation, no audit capture, no response minimization. I have verified this by source inspection and documented the exact commands and their output, so that the claim can be reproduced rather than taken on trust. This is what makes the comparative evaluation meaningful — the baseline is a real system I built in good faith, not a straw man constructed to be defeated.

**What is complete**

The research design is finished. The problem statement, methodology, requirements, threat analysis, and the proposed architecture are all drafted at substantive length, and the evaluation design specifies its instruments, procedures, and reporting rules in advance. I have also written an adversarial self-review anticipating the questions an examiner is most likely to press on.

**What remains**

I want to be direct about this, because the gap is substantial. The governance layer that constitutes the thesis's technical contribution has not been built — none of its eight components exists yet. No evaluation results exist; Chapter 7 is currently scaffolding with every results cell empty. The literature review has been designed but the search has not been executed, which means my gap and novelty claims are at present arguments rather than findings. The adversarial evaluation suite has been designed but not yet authored, the test environment is not provisioned, and ethics approval has not been applied for.

**Planned next steps**

This week I will freeze and tag the baseline so that the comparison cannot later be questioned, provision the containerized DHIS2 and FHIR test environment, and submit the ethics application. Over the following two weeks I will complete the threat register and requirements catalogue, run the literature search, and author and freeze the evaluation suite.

One point of sequencing matters more than the rest, and I would like your explicit agreement on it. The adversarial suite must be written and frozen before I build the governance layer. If I build first and write the tests afterwards, the evaluation becomes a demonstration of what I have already made work, and that weakness cannot be repaired later. I have therefore made this the one commitment in my plan that I do not propose to trade against the schedule.

**Plan to complete and present by the end of November**

I have prepared a ten-week plan running from this week to the end of November. It holds the full documented scope — all six research questions, all eight architecture components, and the full evaluation programme — and compresses the calendar by running the literature review in parallel with implementation. Implementation is allocated three weeks and evaluation two, with the final two weeks for writing the results chapters and preparing the presentation.

I should be candid that this compresses a plan originally estimated at around 35 weeks, and that it leaves essentially no slack. Rather than quietly reduce the scope now or risk discovering an overrun in November, I have written seven contingency triggers with fixed checkpoint dates, each specifying in advance what would be given up and when. If the schedule does not hold, the decision will be made against criteria fixed before the data exists rather than improvised under pressure. I would welcome your view on whether this is the right approach, or whether you would prefer I reduce the scope at the outset.

**Request**

I would be grateful for your review and guidance on the following, and would be glad to meet at your convenience:

1. The two questionnaires, particularly whether the expert instrument covers what you would expect.
2. The scope decision and the contingency triggers, including whether you accept that freezing the evaluation suite before implementation should not be traded against the schedule.
3. The institutional parameters listed in the supervisor review questionnaire — in particular the submission deadline, the presentation date, and what the 12-credit weighting corresponds to in study hours, since my plan currently rests on assumptions about all three.
4. The ethics process and its realistic turnaround, since this determines whether the expert assessment is feasible at all.
5. Whether you could introduce me to a security-literate colleague willing to spend a few hours attempting to defeat the implementation independently, and to a practicing clinician who could spend an hour assessing the clinical significance of certain evaluation outcomes. Both would materially strengthen the work.

I have attached the progress report, the work plan, the scope and feasibility analysis, the evaluation plan, and both questionnaires. The full thesis package and the source code are available in the project repository, and I am happy to provide access.

Thank you for your time. I look forward to your feedback.

Kind regards,

RC Poudel
[Student ID]
[Program]
[Contact details]

---

**Attachments to send:**

1. `planning/07-SUPERVISOR-PROGRESS-REPORT.md`
2. `planning/05-SUPERVISOR-REVIEW-QUESTIONNAIRE.md`
3. `appendices/APPENDIX-E-EXPERT-ASSESSMENT-QUESTIONNAIRE.md`
4. `planning/01-SCOPE-AND-FEASIBILITY.md`
5. `planning/02-WORK-PLAN-AND-TIMELINE.md`
6. `planning/03-EVALUATION-AND-TEST-PLAN.md`

**Before sending, check:**

- [ ] Supervisor's name, title, and preferred form of address
- [ ] Student ID, program title, and contact details
- [ ] Whether the institution prefers PDF attachments to Markdown
- [ ] Whether the repository should be linked, or access granted separately
- [ ] That no attachment contains credentials (the repository's `.env` is git-ignored and must not be attached)
