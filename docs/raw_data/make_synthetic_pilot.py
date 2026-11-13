"""
Generate a SYNTHETIC pilot dataset matching the live Google Form export schema.

PURPOSE: build and debug the analysis pipeline before real responses arrive.

THIS IS NOT RESEARCH DATA. Every row is machine-generated. No human answered
any of these questions. This file must never be reported as results, quoted in
the thesis, or merged with the real response export.

Reproducible: fixed seed. Re-run to regenerate identically.
"""
import random
from datetime import datetime, timedelta

import openpyxl
from openpyxl.styles import Font, PatternFill

SEED = 20260921
random.seed(SEED)

SRC = "Governance of AI-Agent Access to Digital Health Systems in Nepal (Responses).xlsx"
DST = "SYNTHETIC-pilot-responses.xlsx"
N = 103

AGREE = ['1 - Strongly disagree', '2 - Disagree', '3 - Neither agree nor disagree',
         '4 - Agree', '5 - Strongly agree', 'Cannot judge']
FAM = ['None', 'Heard of it', 'Know basics', 'Can use or explain']

Q1 = ["Bachelor's student, health informatics or related program",
      "Master's student, health informatics or related program",
      "Digital health professional working in an organization in Nepal",
      "Both a student and working in digital health",
      "Other"]

MC = {
 2: ['Computer science, IT or software engineering', 'Medicine, nursing, pharmacy or allied health',
     'Public health', 'Engineering (other than software)', 'Management or social sciences', 'Other'],
 3: ['Yes, substantial', 'Yes, limited', 'No'],
 5: ['Kathmandu valley', 'Another urban area in Nepal', 'A rural area in Nepal',
     'Multiple locations in Nepal', 'Outside Nepal'],
 7: ['First year', 'Second year', 'Third year', 'Fourth year or beyond',
     'Coursework completed, thesis or project stage'],
 11: ['Yes - continue to the professional section', 'No - skip the professional section'],
 12: ['Government ministry, department or national program', 'Public hospital or health facility',
      'Private hospital or health facility',
      'National or international non-governmental organization', 'Donor or development partner',
      'Private software or technology company', 'University or research institution',
      'Independent consultant', 'Other'],
 13: ['Software developer or system implementer', 'System or database administrator',
      'Data manager or analyst', 'Clinician or health service provider',
      'Program or project manager', 'IT security or governance',
      'Policy, regulatory or standards role', 'Researcher or academic', 'Other'],
 14: ['Less than 2', '2 to 5', '6 to 10', 'More than 10'],
 15: ['A separate account for each individual user', 'One shared account with limited permissions',
      'One shared account with administrator or superuser permissions',
      'It varies considerably between integrations', 'Do not know'],
 16: ['Always', 'Usually', 'Sometimes', 'Rarely', 'Never', 'Do not know'],
 18: ['Routinely', 'Periodically', 'Only after a problem occurs', 'Never', 'Do not know'],
 27: ['Paper records carried by the patient', 'Manual re-entry of data into a second system',
      'Electronic exchange within a single system or program',
      'Standards-based electronic exchange between different systems', 'Do not know'],
 32: ['Technical capacity and infrastructure', 'Funding', 'Governance, policy and coordination',
      'Workforce skills and training', 'Slow adoption of standards', 'Do not know'],
 40: ['Access no longer being decided for each individual user',
      'Permissions not being limitable to what is actually needed',
      'More data being returned than the task requires',
      'The audit record not identifying the responsible person', 'Cannot judge'],
 50: ['Identity layer - establishing who is actually asking',
      'Policy component - deciding each request against role, scope and purpose',
      'Request gate - enforcing the decision',
      'Approval step - human consent before consequential operations',
      'Credential broker - avoiding shared administrator accounts',
      'Response gate - limiting returned data and marking it as data, not instruction',
      'Audit record - recording both allowed and refused requests', 'Cannot judge'],
 51: ['Identity layer', 'Policy component', 'Request gate', 'Approval step',
      'Credential broker', 'Response gate', 'Audit record', 'Cannot judge'],
 52: ['Yes', 'No', 'Cannot judge'],
 66: ['None', 'Little', 'Moderate', 'Substantial', 'Cannot judge'],
 73: ['0% - blocking legitimate work is never acceptable', 'Less than 1%', 'Less than 5%',
      'Less than 10%', 'It depends', 'Cannot judge'],
 75: ['Less than 50 milliseconds', 'Less than 200 milliseconds', 'Less than 500 milliseconds',
      'Less than 1 second', 'It depends on the operation', 'Cannot judge'],
 80: ['Facility or hospital IT staff', 'The national HMIS or eHealth team',
      'A data protection or governance officer', 'Clinical leadership',
      'Shared between several of these', 'Cannot judge'],
 86: ['Adequate', 'Partially adequate', 'Not adequate', 'Cannot judge'],
 93: ['The problem being described',
      'The Model Context Protocol and how AI assistants connect',
      'The proposed components and how they fit together',
      'The security and privacy concepts',
      'The risk levels applied to different functions',
      'Nothing was difficult', 'Other'],
 95: ['Not viable', 'Viable with major changes', 'Viable with minor changes',
      'Viable as described', 'Cannot judge'],
 96: ['Yes', 'No', 'Unsure'],
 100: ['Yes', 'No'],
}

MULTI = {
 4: ['DHIS2', 'An HL7 FHIR server', 'A hospital or facility electronic medical record system',
     'Terminology or coding systems (SNOMED CT, ICD-10 or ICD-11, Open Concept Lab)',
     'National HMIS reporting processes', 'None of the above'],
 6: ['The architecture summary', 'The recorded demonstration', 'Neither'],
 8: ['Health data exchange standards such as HL7 or FHIR',
     'DHIS2 or health management information systems',
     'Clinical terminology and coding systems',
     'Information security (authentication, authorization, access control)',
     'Data protection and privacy law',
     'Artificial intelligence or machine learning applied to health', 'None of these'],
 17: ['Permissions decided separately for each function or endpoint',
      'Limiting returned data to what the task requires',
      "The individual user's identity carried through to the health system",
      'Audit records for requests that were refused, not only those allowed',
      'Human approval required before data is written or deleted', 'None of these', 'Do not know'],
 59: ['OAuth 2.0 or OpenID Connect', 'SMART on FHIR', 'FHIR AuditEvent',
      'ISO/IEC 27001 or ISO 27799', 'NIST zero trust architecture guidance',
      "Nepal's data protection and electronic transactions law", 'Do not know', 'Other'],
 67: ['Reading data the user is not entitled to see',
      'Retrieving far more data than the task requires',
      'Writing or changing records without authorization',
      'Acting on instructions hidden inside retrieved records',
      'Summarizing information incorrectly',
      'Taking actions that cannot afterwards be reviewed', 'Other'],
 88: ['National data protection law', 'Health sector regulation or ministry directives',
      'Institutional or hospital policy', 'Donor or implementing partner requirements',
      'None that I am aware of', 'Do not know'],
}

AGREE_COLS = list(range(9, 11)) + list(range(28, 32)) + list(range(34, 40)) + \
             list(range(43, 50)) + list(range(54, 59)) + list(range(61, 66)) + \
             list(range(68, 73)) + list(range(76, 80)) + list(range(81, 86)) + \
             list(range(89, 93)) + list(range(98, 100))
FAM_COLS = list(range(19, 27))

TEXT_REQUIRED = [41, 53, 74, 97, 101, 102, 103]
TEXT_OPTIONAL = [33, 42, 60, 87, 94, 104]

# Reverse-worded items: agreement indicates an UNFAVORABLE view of the proposal.
REVERSE = {29, 30, 31, 38, 49, 57, 71, 79}

STUDENT_B = list(range(7, 12))          # Q9, Q10, Q11, Q12, routing
PROF_C = list(range(12, 19))            # Q13 - Q19


def agree_for(profile, col):
    """Draw an agreement value shaped by respondent profile, so the pipeline
    has something non-uniform to detect. Distributions are invented."""
    fam = profile["familiarity"]
    # students judging operational feasibility -> more 'Cannot judge'
    if (profile["kind"] == "student" and col in (68, 69, 70, 71, 72, 76, 77, 78, 79)
            and random.random() < 0.34):
        return 'Cannot judge'
    if fam == "low" and random.random() < 0.18:
        return 'Cannot judge'
    base = [0.03, 0.09, 0.18, 0.42, 0.25, 0.03]
    if col in REVERSE:
        base = [0.22, 0.34, 0.20, 0.15, 0.06, 0.03]
    return random.choices(AGREE, weights=base)[0]


def fam_for(profile, col):
    w = {"low": [0.42, 0.34, 0.18, 0.06],
         "mid": [0.16, 0.30, 0.36, 0.18],
         "high": [0.05, 0.15, 0.36, 0.44]}[profile["familiarity"]]
    if col == 23:   # MCP - unfamiliar to nearly everyone
        w = [w[0] + 0.34, w[1] + 0.06, max(w[2] - 0.25, 0.02), max(w[3] - 0.15, 0.01)]
    if col == 19 and profile["kind"] == "professional":   # DHIS2
        w = [0.03, 0.10, 0.32, 0.55]
    s = sum(w)
    return random.choices(FAM, weights=[x / s for x in w])[0]


def multi_for(col, profile):
    opts = MULTI[col]
    if col == 6:
        # stimulus exposure: some respondents reviewed nothing
        r = random.random()
        if r < 0.62: return 'The architecture summary'
        if r < 0.80: return 'The architecture summary, The recorded demonstration'
        if r < 0.88: return 'The recorded demonstration'
        return 'Neither'
    pool = [o for o in opts if o not in ('None of the above', 'None of these',
                                         'Do not know', 'Other',
                                         'None that I am aware of')]
    k = random.randint(1, max(1, min(len(pool), 4)))
    return ', '.join(sorted(random.sample(pool, k), key=opts.index))


def build():
    wb_src = openpyxl.load_workbook(SRC)
    headers = [c.value for c in wb_src.active[1]]
    assert len(headers) == 105, f"expected 105 columns, found {len(headers)}"

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "SYNTHETIC Form Responses"

    ws.append(headers + ["SYNTHETIC_RECORD", "SYNTHETIC_NOTE"])
    fill = PatternFill("solid", fgColor="FFF2CC")
    for c in ws[1]:
        c.font = Font(bold=True, size=9)
        c.fill = fill

    # respondent mix: 55 students, 35 professionals, 8 both, 5 other = 103
    kinds = (["student"] * 55) + (["professional"] * 35) + (["both"] * 8) + (["other"] * 5)
    assert len(kinds) == N
    random.shuffle(kinds)

    # Naive on purpose: the Google Forms export it mimics is local wall time.
    start = datetime(2026, 10, 6, 9, 0, 0)  # noqa: DTZ001
    for i, kind in enumerate(kinds):
        profile = {
            "kind": kind,
            "familiarity": random.choices(
                ["low", "mid", "high"],
                weights=[0.50, 0.35, 0.15] if kind == "student" else [0.18, 0.42, 0.40])[0],
        }
        row = [None] * 105
        ts = start + timedelta(days=random.randint(0, 24),
                               hours=random.randint(0, 11),
                               minutes=random.randint(0, 59))
        row[0] = ts.strftime("%Y/%m/%d %I:%M:%S %p GMT+5:45")

        if kind == "student":
            row[1] = random.choice(Q1[0:2])
        elif kind == "professional":
            row[1] = Q1[2]
        elif kind == "both":
            row[1] = Q1[3]
        else:
            row[1] = Q1[4]

        answers_b = kind in ("student", "both")
        answers_c = kind in ("professional", "both")

        for col in range(2, 105):
            if col in STUDENT_B and not answers_b:
                continue
            if col in PROF_C and not answers_c:
                continue
            if col == 11:
                row[11] = MC[11][0] if kind == "both" else MC[11][1]
                continue
            if col in MC:
                row[col] = random.choice(MC[col])
            elif col in MULTI:
                row[col] = multi_for(col, profile)
            elif col in AGREE_COLS:
                row[col] = agree_for(profile, col)
            elif col in FAM_COLS:
                row[col] = fam_for(profile, col)
            elif col in TEXT_REQUIRED:
                row[col] = f"[SYNTHETIC free-text placeholder - row {i + 1}, column {col}]"
            elif col in TEXT_OPTIONAL and random.random() < 0.45:
                row[col] = f"[SYNTHETIC optional free-text placeholder - row {i + 1}]"

        ws.append(row + ["SYNTHETIC",
                         "Machine-generated. Not a real response. Do not report as results."])

    ws.freeze_panes = "A2"
    for col in ("A", "B", "C"):
        ws.column_dimensions[col].width = 28

    # a second sheet that states plainly what this file is
    notes = wb.create_sheet("READ ME FIRST", 0)
    for r in [
        ["SYNTHETIC PILOT DATA - NOT RESEARCH DATA"],
        [""],
        ["This workbook contains machine-generated responses. No human answered any question."],
        ["It exists to build and debug the analysis pipeline before real responses are collected."],
        [""],
        ["DO NOT:"],
        ["  - report any value from this file as a research result"],
        ["  - quote any free-text cell in the thesis (all are visible placeholders)"],
        ["  - merge this file with the real Google Form export"],
        ["  - submit these rows to the live form"],
        [""],
        ["Generated by: docs/raw_data/make_synthetic_pilot.py"],
        [f"Random seed: {SEED} (re-running reproduces this file exactly)"],
        [f"Rows: {N}"],
        [""],
        ["KNOWN LIMITATION OF THE CURRENT FORM, VISIBLE IN THIS FILE:"],
        ["Q1 does not record which university a student attends, and Q7 (level and"],
        ["university) was deleted from the live form. Pokhara University appears nowhere."],
        ["Disaggregation into KU bachelor's / KU master's / PU master's is therefore"],
        ["IMPOSSIBLE with the current instrument. This file reproduces that limitation"],
        ["faithfully rather than hiding it."],
    ]:
        notes.append(r)
    notes["A1"].font = Font(bold=True, size=14, color="9B1C1C")
    notes["A6"].font = Font(bold=True)
    notes["A16"].font = Font(bold=True)
    notes.column_dimensions["A"].width = 95

    wb.save(DST)
    print(f"wrote {DST}: {ws.max_row - 1} synthetic rows x {ws.max_column} columns")


if __name__ == "__main__":
    build()
