# Architecture Summary — Survey Companion Sheet

**Study:** Governance of AI-Agent Access to Digital Health Systems in Nepal
**Purpose of this sheet:** background for survey respondents, mainly Sections F–L. It is a plain-language summary of the proposed design, not a product description. You are not asked to test or endorse software.

---

## 1. The problem

The Model Context Protocol (MCP) makes it cheap to connect an AI assistant to a national HMIS (DHIS2), a clinical data server (HL7 FHIR) and a terminology service (Nepal OCL). A typical connector logs in with **one shared service account**.

When that happens, the backend sees one account instead of the clinician, data manager or programme officer who actually asked. Three controls the health systems already have are weakened:

- **per-user permissions** collapse to the shared account's permissions
- **organisational-unit scoping** stops reflecting the real requester
- **audit trails** no longer name a responsible person

A second problem is specific to AI: data retrieved from a backend arrives in the assistant's context and can be read as if it were an instruction (indirect prompt injection).

## 2. The proposed layer

A governance layer sits between the AI assistant and the health systems. The connectors themselves are **not rewritten** — mediation is applied around them.

```
  Human user → AI assistant (MCP client)        ← untrusted side
                      │  authenticated session, acting user carried
  ────────────────────┼───────────────────────────────────────────
   GOVERNED MCP SERVER│
     ① Identity        who is really asking (OAuth 2.0 / OIDC)
     ② Policy decision may this user do this, at this scope, for this task?
     ③ Request gate    enforces the decision; validates and binds arguments
     ④ Approval gate   pauses consequential actions for human assent
     ⑤ Credential broker scoped credentials, never a superuser account
     ⑥ Connectors      existing tools, unmodified
     ⑦ Response gate   minimise, redact, cap volume, tag content as DATA
     ⑧ Audit sink      append-only record of every call, allowed or denied
  ────────────────────┼───────────────────────────────────────────
   BACKENDS  DHIS2 · FHIR R5 · Nepal OCL   (keep their own authz and audit)
```

## 3. Three design principles

| Principle | Meaning |
|---|---|
| **No implicit trust** | Every single call is judged on its own. Being allowed one request grants nothing for the next. |
| **The agent is a delegate** | Authority = the human's authority ∩ the agent's permitted tools. Never their union, never the backend credential's authority. |
| **Data is not instruction** | Content returned by any backend is marked as data and cannot trigger a privileged action. |

## 4. Risk tiers

Functions are grouped by what they can expose or change, and controls scale with the tier.

| Tier | What it covers | Approx. count | Controls applied |
|---|---|---|---|
| **T0** | Public reference data (terminology) | 37 | Authentication; provenance tagging |
| **T1** | Aggregate and metadata; no individual disclosure | 10 | Org-unit scoping; volume cap; aggregate-only |
| **T2** | Individual-level reads | 7 | Patient-scope binding; minimisation; full audit; bulk reads need approval |
| **T3** | Writes and deletes | 5 | Human assent mandatory; schema-validated; delete disabled by default |

## 5. Authorisation: four dimensions, all must pass

- **Subject** — which authenticated human, in which role
- **Object** — which tool, at which tier
- **Scope** — is the requested org unit / programme / patient within their reach
- **Purpose** — what task declared this call

Purpose can only **narrow** what is returned, never widen it. A false purpose claim therefore cannot yield more data than the user was already entitled to. An indeterminate decision **denies** (fail closed).

## 6. Status, stated honestly

Implemented today: the connectors to DHIS2, FHIR R5 and Nepal OCL (component ⑥), and partial credential scoping (⑤).
Designed but not yet built: identity, policy decision, request gate, approval gate, response gate and audit sink (①–④, ⑦–⑧).

Known limits: the task/purpose declaration originates on the untrusted side and is not independently verifiable; backends differ in how far they support per-user token exchange.

## 7. What the survey asks of you

Your informed judgement on whether the problem is real in Nepal's context, whether these components address it, whether the tiering is sensible, and whether the controls would be workable in practice. **Please do not include any patient data, any named system of your employer, or details of any security incident.**
