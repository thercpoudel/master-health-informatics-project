/**
 * Builds the thesis questionnaire in Google Forms.
 *
 * Source of truth: docs/thesis/Thesis-Questionnaire.docx (Version 2.0)
 * Target form:     https://docs.google.com/forms/d/1MwMSn94yVU9oZIlHWVgxAiHv94zqVCkp9Mwe2Nu3GO8/edit
 *
 * HOW TO RUN
 *   1. Open the form, click the three-dot menu, choose "Apps Script".
 *   2. Delete the placeholder code, paste this entire file, save.
 *   3. Select the function "buildQuestionnaire" and click Run.
 *   4. Authorize when prompted (first run only).
 *   5. Reload the form.
 *
 * WARNING: WIPE_EXISTING deletes every item already on the form.
 * Set it to false if the form already contains content you want to keep.
 */

const FORM_ID = '1MwMSn94yVU9oZIlHWVgxAiHv94zqVCkp9Mwe2Nu3GO8';
const WIPE_EXISTING = true;

const AGREE = [
  '1 - Strongly disagree',
  '2 - Disagree',
  '3 - Neither agree nor disagree',
  '4 - Agree',
  '5 - Strongly agree',
  'Cannot judge'
];

const FAMILIAR = [
  'None',
  'Heard of it',
  'Know basics',
  'Can use or explain'
];

// ---------------------------------------------------------------- build
// buildQuestionnaire is defined FIRST on purpose: the Apps Script Run
// dropdown defaults to the first function in the file.
function buildQuestionnaire() {
  const form = FormApp.openById(FORM_ID);

  if (WIPE_EXISTING) {
    const items = form.getItems();
    for (let i = items.length - 1; i >= 0; i--) form.deleteItem(items[i]);
  }

  // ---------- form-level settings ----------
  form.setTitle('Governance of AI-Agent Access to Digital Health Systems in Nepal');
  form.setDescription(
    'A survey of health informatics students and digital health professionals on a proposed ' +
    'Model Context Protocol mediation layer over DHIS2, HL7 FHIR and terminology services.\n\n' +
    'Researcher: RC Poudel  |  Supervisor: [TO BE COMPLETED]  |  Institution: [TO BE COMPLETED]\n' +
    'Ethics approval reference: [TO BE COMPLETED]\n\n' +
    'Approximate completion time: 25 to 30 minutes.\n' +
    'Your responses are anonymous. You may answer open questions in English or Nepali.'
  );
  form.setCollectEmail(false);          // anonymity is promised in the consent section
  form.setLimitOneResponsePerUser(false);
  form.setProgressBar(true);
  form.setShuffleQuestions(false);
  form.setAllowResponseEdits(false);
  form.setPublishingSummary(false);
  form.setConfirmationMessage(
    'Thank you for completing this questionnaire.\n\n' +
    'Your responses have been recorded anonymously and will be reported only in aggregate, ' +
    'with short anonymized quotations. Neither you, your university, nor your organization ' +
    'will be identified.\n\n' +
    'A summary of the findings will be made available on request. ' +
    'Researcher: [TO BE COMPLETED - email]'
  );

  // =========================================================== PAGE 1
  header(form, 'Introduction',
    'Software that connects AI assistants to health information systems has become inexpensive to build. ' +
    'Using the Model Context Protocol (MCP), a developer can expose a national health management ' +
    'information system, a clinical data server and a terminology service to an AI assistant in a few ' +
    'thousand lines of code.\n\n' +
    'This study examines what happens to security and privacy controls at that connection point. Systems ' +
    'such as DHIS2 and HL7 FHIR servers enforce per-user permissions, organizational-unit scoping and ' +
    'their own audit trails. When access is mediated by an AI assistant that logs in with a single shared ' +
    'account, those controls can be lost: the health system sees one account rather than the individual ' +
    'clinician, data manager or program officer who actually made the request.\n\n' +
    'The research designs, builds and evaluates a governance layer intended to restore four properties: ' +
    'access decided per user, permissions limited to what is needed, data limited to what the task ' +
    'requires, and an audit record that identifies the responsible person.');

  header(form, 'Why your input is needed',
    'Two groups are surveyed. Health informatics students at Kathmandu University and Pokhara University ' +
    'are surveyed because they are being trained to build and manage these systems. Digital health ' +
    'professionals working in organizations across Nepal are surveyed because they can speak to ' +
    'operational practice. Some questions are addressed to one group only, and the form says which.\n\n' +
    'This is not a validation of the software, and the study will not describe it as one. Responses are ' +
    'reported as survey evidence of informed opinion.\n\n' +
    'You are NOT asked about any patient record, about your employer\'s systems by name, about your ' +
    'organization\'s security posture, or about any incident. Please do not include such information.');

  header(form, 'Participant information',
    'WHO IS CONDUCTING THIS STUDY: RC Poudel, [TO BE COMPLETED - program, institution], supervised by ' +
    '[TO BE COMPLETED]. This study is conducted for a master\'s thesis.\n\n' +
    'WHAT PARTICIPATION INVOLVES: Reading a short architecture summary and completing this form, ' +
    'approximately 25 to 30 minutes.\n\n' +
    'VOLUNTARY PARTICIPATION: Participation is entirely voluntary. You may decline any question and may ' +
    'withdraw without giving a reason, and without any consequence, up to [TO BE COMPLETED - withdrawal ' +
    'deadline].\n\n' +
    'FOR STUDENTS: Participation is not part of any course, is not assessed, and has no effect whatsoever ' +
    'on your grades, your standing in your program, or your relationship with any member of faculty. Your ' +
    'decision will not be reported to your department.\n\n' +
    'FOR PROFESSIONALS: Participation is independent of your employment. You are asked for your personal ' +
    'professional judgment, not for a statement on behalf of your organization.\n\n' +
    'CONFIDENTIALITY: Responses are anonymous. Email addresses are not collected. Reporting is limited to ' +
    'aggregated results and short anonymized quotations. Where a group is too small for aggregation to ' +
    'protect identity, results for that group are merged or withheld.\n\n' +
    'DATA HANDLING: Data is stored at [TO BE COMPLETED] and retained until [TO BE COMPLETED]. The data ' +
    'controller is [TO BE COMPLETED]. No personal health information and no patient data is collected.\n\n' +
    'QUESTIONS: Researcher [TO BE COMPLETED - email]. Supervisor [TO BE COMPLETED]. ' +
    'Ethics committee [TO BE COMPLETED].');

  cb(form, 'Consent - please confirm all six statements',
    [
      'I have read and understood the participant information above.',
      'I have had the opportunity to ask questions about the study.',
      'I understand that participation is voluntary, that I may skip any question, and that I may withdraw before the stated date without giving a reason.',
      'I understand that participation has no effect on my grades, academic standing, or employment.',
      'I understand that my responses will be anonymized and that short anonymized quotations may be published.',
      'I consent to take part in this study.'
    ], true, 6,
    'All six must be confirmed to proceed. If you do not wish to take part, please close this form.')
    .setValidation(
      FormApp.createCheckboxValidation()
        .setHelpText('All six statements must be confirmed in order to take part.')
        .requireSelectExactly(6)
        .build()
    );

  mc(form, 'Optional: I consent to a follow-up conversation of up to 20 minutes',
     ['Yes', 'No'], false,
     'Optional. If yes, contact details are collected separately so that this form remains anonymous.');

  header(form, 'How to answer',
    'AGREEMENT SCALE (Sections E to N): 1 Strongly disagree, 2 Disagree, 3 Neither agree nor disagree, ' +
    '4 Agree, 5 Strongly agree, Cannot judge.\n\n' +
    'FAMILIARITY SCALE (Section D only): None, Heard of it, Know basics, Can use or explain.\n\n' +
    'Some statements are worded so that agreement indicates a favorable view of the proposal, and others ' +
    'so that agreement indicates an unfavorable view. This is deliberate, to avoid leading responses. ' +
    'Please read each statement on its own terms.\n\n' +
    'Selecting "Cannot judge" is a useful answer, not a failure to answer.');

  // =========================================================== SECTION A
  const pgA = page(form, 'Section A. Respondent profile', 'Everyone answers this section.');

  const q1 = form.addMultipleChoiceItem()
    .setTitle('Q1. Which best describes you?')
    .setRequired(true)
    .setHelpText('Your answer determines which sections you are shown next.');

  mc(form, 'Q2. What is your main academic background?',
     ['Computer science, IT or software engineering',
      'Medicine, nursing, pharmacy or allied health',
      'Public health',
      'Engineering (other than software)',
      'Management or social sciences',
      'Other'], true);

  mc(form, 'Q3. Have you had practical exposure to a health information system that is actually in use ' +
           '(through work, internship, research or a placement)?',
     ['Yes, substantial', 'Yes, limited', 'No'], true);

  cb(form, 'Q4. Which of the following have you worked with or studied in depth?',
     ['DHIS2',
      'An HL7 FHIR server',
      'A hospital or facility electronic medical record system',
      'Terminology or coding systems (SNOMED CT, ICD-10 or ICD-11, Open Concept Lab)',
      'National HMIS reporting processes',
      'None of the above'], true, 1);

  mc(form, 'Q5. Where is most of your work or study based?',
     ['Kathmandu valley', 'Another urban area in Nepal', 'A rural area in Nepal',
      'Multiple locations in Nepal', 'Outside Nepal'], true);

  cb(form, 'Q6. Which materials did you review before completing this questionnaire?',
     ['The architecture summary', 'The recorded demonstration', 'Neither'], true, 1);

  // =========================================================== SECTION B
  const pgB = page(form, 'Section B. For students',
    'Answer this section only if you are currently a student.');

  mc(form, 'Q7. Which level are you studying at?',
     ['Bachelor\'s, Kathmandu University',
      'Master\'s, Kathmandu University',
      'Master\'s, Pokhara University'], true);

  shortText(form, 'Q8. What is the exact name of your program?', true,
    '[TO BE VERIFIED - replace with a single-choice list once the exact program titles at each ' +
    'university are confirmed.]');

  mc(form, 'Q9. Which year or semester are you currently in?',
     ['First year', 'Second year', 'Third year', 'Fourth year or beyond',
      'Coursework completed, thesis or project stage'], true);

  cb(form, 'Q10. Which of these topics has your program covered so far?',
     ['Health data exchange standards such as HL7 or FHIR',
      'DHIS2 or health management information systems',
      'Clinical terminology and coding systems',
      'Information security (authentication, authorization, access control)',
      'Data protection and privacy law',
      'Artificial intelligence or machine learning applied to health',
      'None of these'], true, 1);

  agreeGrid(form, 'Q11-Q12. Please rate the following statements', [
    'Q11. My program has prepared me to assess the security and privacy of a health information system.',
    'Q12. My program has given me a clear understanding of how health data is exchanged between systems in Nepal.'
  ]);

  const qBend = form.addMultipleChoiceItem()
    .setTitle('Are you also currently working in a digital health role in an organization?')
    .setRequired(true)
    .setHelpText('This question routes you to the correct next section. It is not a research question.');

  // =========================================================== SECTION C
  const pgC = page(form, 'Section C. For digital health professionals',
    'Answer this section only if you work in digital health in an organization.');

  mc(form, 'Q13. What type of organization do you work for?',
     ['Government ministry, department or national program',
      'Public hospital or health facility',
      'Private hospital or health facility',
      'National or international non-governmental organization',
      'Donor or development partner',
      'Private software or technology company',
      'University or research institution',
      'Independent consultant',
      'Other'], true);

  mc(form, 'Q14. What is your primary role?',
     ['Software developer or system implementer',
      'System or database administrator',
      'Data manager or analyst',
      'Clinician or health service provider',
      'Program or project manager',
      'IT security or governance',
      'Policy, regulatory or standards role',
      'Researcher or academic',
      'Other'], true);

  mc(form, 'Q15. How many years have you worked in digital health or health information systems?',
     ['Less than 2', '2 to 5', '6 to 10', 'More than 10'], true);

  mc(form, 'Q16. In integrations you are familiar with, how is the login account for connecting an ' +
           'external tool to a health system usually configured?',
     ['A separate account for each individual user',
      'One shared account with limited permissions',
      'One shared account with administrator or superuser permissions',
      'It varies considerably between integrations',
      'Do not know'], true);

  mc(form, 'Q17. In those integrations, is the identity of the person who made a request usually passed ' +
           'through to the health system?',
     ['Always', 'Usually', 'Sometimes', 'Rarely', 'Never', 'Do not know'], true);

  cb(form, 'Q18. Which of the following are actually present in integrations you are familiar with?',
     ['Permissions decided separately for each function or endpoint',
      'Limiting returned data to what the task requires',
      'The individual user\'s identity carried through to the health system',
      'Audit records for requests that were refused, not only those allowed',
      'Human approval required before data is written or deleted',
      'None of these',
      'Do not know'], true, 1);

  mc(form, 'Q19. In practice, how often are audit logs of such integrations actually reviewed?',
     ['Routinely', 'Periodically', 'Only after a problem occurs', 'Never', 'Do not know'], true);

  // =========================================================== SECTION D
  const pgD = page(form, 'Section D. Familiarity with relevant topics',
    'Everyone answers this section. This uses the familiarity scale, not the agreement scale. ' +
    'There is no expectation that you are familiar with all of these - honest answers here help the ' +
    'study interpret the rest of your responses correctly.');

  famGrid(form, 'Q20-Q27. How familiar are you with each of the following?', [
    'Q20. DHIS2',
    'Q21. HL7 FHIR',
    'Q22. Clinical terminology services (SNOMED CT, ICD-11, Open Concept Lab)',
    'Q23. Health data interoperability in general',
    'Q24. Model Context Protocol (MCP)',
    'Q25. Large language models and AI agents',
    'Q26. Authentication and authorization concepts in software',
    'Q27. Data protection and privacy law applicable in Nepal'
  ]);

  // =========================================================== SECTION E
  page(form, 'Section E. Health data exchange in Nepal', 'Everyone answers this section.');

  mc(form, 'Q28. Based on your study or experience, how is patient information most commonly ' +
           'transferred between health facilities in Nepal?',
     ['Paper records carried by the patient',
      'Manual re-entry of data into a second system',
      'Electronic exchange within a single system or program',
      'Standards-based electronic exchange between different systems',
      'Do not know'], true);

  agreeGrid(form, 'Q29-Q32. Please rate the following statements', [
    'Q29. Health data in Nepal is fragmented across systems that do not exchange information easily.',
    'Q30. Standards such as HL7 FHIR are already widely used in Nepal.',
    'Q31. Clinical terminology standardization is well established in Nepali health systems.',
    'Q32. Organizations in Nepal are currently prepared to manage the risks of AI assistants accessing health data.'
  ]);

  mc(form, 'Q33. In your view, what is the biggest barrier to health data interoperability in Nepal?',
     ['Technical capacity and infrastructure',
      'Funding',
      'Governance, policy and coordination',
      'Workforce skills and training',
      'Slow adoption of standards',
      'Do not know'], true);

  longText(form, 'Q34. (Optional) Briefly describe one health data sharing or access problem you have ' +
                 'observed or studied in Nepal.', false);

  // =========================================================== SECTION F
  page(form, 'Section F. Problem recognition',
    'Everyone answers this section.\n\n' +
    'The study identifies four properties that can be lost when a health system is accessed through an ' +
    'AI assistant: access decided per user, permissions limited to what is needed, data limited to what ' +
    'the task requires, and an audit record identifying the responsible person.');

  agreeGrid(form, 'Q35-Q40. Please rate the following statements', [
    'Q35. If an AI assistant connects to a health system using one shared administrator account, it becomes impossible to tell which person requested which data.',
    'Q36. An AI assistant should only be able to see the data that the person using it is permitted to see.',
    'Q37. Returning a patient\'s complete record when only two or three facts are needed is a privacy problem.',
    'Q38. Text written inside a patient record could be used to influence an AI assistant\'s behavior.',
    'Q39. Standard measures such as encryption, passwords and firewalls are sufficient to manage the risks described.',
    'Q40. An AI assistant presents greater risk than a conventional software application holding the same account.'
  ]);

  mc(form, 'Q41. Of the four problems identified, which would concern you most in practice?',
     ['Access no longer being decided for each individual user',
      'Permissions not being limitable to what is actually needed',
      'More data being returned than the task requires',
      'The audit record not identifying the responsible person',
      'Cannot judge'], true);

  longText(form, 'Q42. Please briefly explain your answer to Q41.', true);

  longText(form, 'Q43. (Optional) Is there a risk in this area that the architecture summary does not ' +
                 'describe?', false);

  // =========================================================== SECTION G
  page(form, 'Section G. Assessment of the proposed solution',
    'Everyone answers this section.\n\n' +
    'The proposed layer sits between the AI assistant and the health systems. Its parts are: an identity ' +
    'layer that establishes who is asking; a policy component that decides whether the request is ' +
    'allowed; a request gate that enforces the decision; an approval step for actions that change data; ' +
    'a credential broker that avoids using administrator accounts; a response gate that limits what is ' +
    'returned and marks retrieved content as data rather than instruction; and an audit record. ' +
    'Functions are grouped into risk levels, from public reference lookups through aggregate reporting ' +
    'and individual patient records to operations that write data.');

  agreeGrid(form, 'Q44-Q50. Please rate the following statements', [
    'Q44. The components described address the problems identified in Section F.',
    'Q45. Grouping functions into risk levels is a reasonable way to apply different degrees of control.',
    'Q46. Requiring every access decision to be traced to an identified person is the right principle.',
    'Q47. Limiting returned data to what the stated task requires is necessary, not merely desirable.',
    'Q48. Requiring explicit human approval before any operation that writes or deletes data is proportionate.',
    'Q49. The audit record described would capture what an organization needs after a problem occurs.',
    'Q50. The design is more complex than the problem justifies.'
  ]);

  mc(form, 'Q51. Which single component do you think would deliver the most benefit?',
     ['Identity layer - establishing who is actually asking',
      'Policy component - deciding each request against role, scope and purpose',
      'Request gate - enforcing the decision',
      'Approval step - human consent before consequential operations',
      'Credential broker - avoiding shared administrator accounts',
      'Response gate - limiting returned data and marking it as data, not instruction',
      'Audit record - recording both allowed and refused requests',
      'Cannot judge'], true);

  mc(form, 'Q52. Which component do you think would deliver the least benefit relative to its cost?',
     ['Identity layer', 'Policy component', 'Request gate', 'Approval step',
      'Credential broker', 'Response gate', 'Audit record', 'Cannot judge'], true);

  mc(form, 'Q53. Is there an important control missing from the design?',
     ['Yes', 'No', 'Cannot judge'], true);

  longText(form, 'Q54. If you answered Yes to Q53, what is missing? Otherwise write "not applicable".',
           true);

  // =========================================================== SECTION H
  page(form, 'Section H. Interoperability and standards', 'Everyone answers this section.');

  agreeGrid(form, 'Q55-Q59. Please rate the following statements', [
    'Q55. Applying these controls once in a middle layer is better than building them separately into every health system.',
    'Q56. A layer of this kind could work with DHIS2 as it is used in Nepal.',
    'Q57. The approach would be compatible with FHIR-based clinical systems.',
    'Q58. Because terminology services are public and read-only, they need little governance attention.',
    'Q59. Where a health system cannot accept individual user accounts, it is acceptable for the middle layer to apply the access rules on its behalf.'
  ]);

  cb(form, 'Q60. Which standards or frameworks would you expect a layer of this kind to align with?',
     ['OAuth 2.0 or OpenID Connect',
      'SMART on FHIR',
      'FHIR AuditEvent',
      'ISO/IEC 27001 or ISO 27799',
      'NIST zero trust architecture guidance',
      'Nepal\'s data protection and electronic transactions law',
      'Do not know',
      'Other'], true, 1);

  longText(form, 'Q61. (Optional) What practical obstacle would you expect this design to face in Nepal?',
           false);

  // =========================================================== SECTION I
  page(form, 'Section I. AI assistants, the protocol, and decision support',
    'Everyone answers this section.\n\n' +
    'The Model Context Protocol standardizes how an AI assistant discovers and calls the functions a ' +
    'system offers. It does not currently specify how those calls should be authorized, how much data ' +
    'should be returned, or what should be recorded.');

  agreeGrid(form, 'Q62-Q66. Please rate the following statements', [
    'Q62. Standardizing how an AI assistant connects to a system, without also standardizing who is allowed to do what, is a gap worth addressing.',
    'Q63. Controls of this kind should be part of the protocol itself rather than left to each developer.',
    'Q64. That an AI assistant may behave differently on separate runs with the same input changes how such a system should be tested.',
    'Q65. An AI assistant should be permitted to read individual patient records in routine health service operation.',
    'Q66. Where an AI assistant supports a decision, the health worker should be able to see which data it was given and which it was refused.'
  ]);

  mc(form, 'Q67. Retrieved data can be marked as "data, not instruction" so that an AI assistant does ' +
           'not act on text hidden inside it. If AI clients are not required to respect that marking, ' +
           'how much protection does it give?',
     ['None', 'Little', 'Moderate', 'Substantial', 'Cannot judge'], true);

  cb(form, 'Q68. Which AI assistant behaviors would concern you most in a health setting?',
     ['Reading data the user is not entitled to see',
      'Retrieving far more data than the task requires',
      'Writing or changing records without authorization',
      'Acting on instructions hidden inside retrieved records',
      'Summarizing information incorrectly',
      'Taking actions that cannot afterwards be reviewed',
      'Other'], true, 1);

  // =========================================================== SECTION J
  page(form, 'Section J. Usability and usefulness',
    'Everyone answers this section.\n\n' +
    'These questions ask what you would EXPECT. They do not assume you have used the software. ' +
    'Please select "Cannot judge" where you would prefer not to speculate.');

  agreeGrid(form, 'Q69-Q73. Please rate the following statements', [
    'Q69. The controls described would be understandable to the staff who have to work within them.',
    'Q70. Requiring human approval before writing data would be accepted by front-line health workers in Nepal.',
    'Q71. A refusal message stating the reason and the rule applied would be more useful than a generic error.',
    'Q72. These controls would noticeably slow down routine work.',
    'Q73. A system of this kind would be useful in health settings in Nepal.'
  ]);

  mc(form, 'Q74. What proportion of legitimate work being blocked, or returned with information missing, ' +
           'would you consider the maximum acceptable in health service use?',
     ['0% - blocking legitimate work is never acceptable',
      'Less than 1%', 'Less than 5%', 'Less than 10%',
      'It depends', 'Cannot judge'], true);

  longText(form, 'Q75. Which aspect of this design would be most burdensome in day-to-day use?', true);

  // =========================================================== SECTION K
  page(form, 'Section K. Technical and reliability considerations',
    'Everyone answers this section. If you do not have a technical background, "Cannot judge" is an ' +
    'appropriate answer to any of these.');

  mc(form, 'Q76. How much additional response time per request would be acceptable in exchange for ' +
           'these controls?',
     ['Less than 50 milliseconds', 'Less than 200 milliseconds', 'Less than 500 milliseconds',
      'Less than 1 second', 'It depends on the operation', 'Cannot judge'], true);

  agreeGrid(form, 'Q77-Q80. Please rate the following statements', [
    'Q77. If the component that decides permissions becomes unavailable, refusing all requests until it recovers is the correct behavior.',
    'Q78. The work of maintaining the permission rules would be manageable for organizations in Nepal.',
    'Q79. Writing an audit record for every request would be sustainable on the infrastructure available in Nepal.',
    'Q80. The added complexity of this layer creates reliability risks that outweigh its benefits.'
  ]);

  mc(form, 'Q81. Who should be responsible for maintaining the rules that decide who may do what?',
     ['Facility or hospital IT staff',
      'The national HMIS or eHealth team',
      'A data protection or governance officer',
      'Clinical leadership',
      'Shared between several of these',
      'Cannot judge'], true);

  // =========================================================== SECTION L
  page(form, 'Section L. Security, privacy and governance', 'Everyone answers this section.');

  agreeGrid(form, 'Q82-Q86. Please rate the following statements', [
    'Q82. Recording requests that were refused, as well as those allowed, is necessary for accountability.',
    'Q83. Replacing identifying values in audit records with a one-way code is an appropriate balance between accountability and privacy.',
    'Q84. A mode in which the AI assistant can only read and never write data would be the right default for early deployments.',
    'Q85. The organization deploying such a layer, rather than the software supplier, should be accountable for its permission rules.',
    'Q86. Existing law and policy in Nepal would require controls of this kind before an AI assistant could access patient data.'
  ]);

  mc(form, 'Q87. The purpose of a request is stated by the AI assistant itself, which the design treats ' +
           'as untrusted. The stated safeguard is that a declared purpose can only reduce what is ' +
           'returned, never increase it. Is that safeguard adequate?',
     ['Adequate', 'Partially adequate', 'Not adequate', 'Cannot judge'], true);

  longText(form, 'Q88. (Optional) Please briefly explain your answer to Q87.', false);

  cb(form, 'Q89. Which governance or regulatory requirements do you think would apply to a deployment ' +
           'of this kind in Nepal?',
     ['National data protection law',
      'Health sector regulation or ministry directives',
      'Institutional or hospital policy',
      'Donor or implementing partner requirements',
      'None that I am aware of',
      'Do not know'], true, 1);

  // =========================================================== SECTION M
  page(form, 'Section M. Understanding and educational relevance',
    'Everyone answers this section. These questions help the study interpret the other responses ' +
    'correctly, and identify where the material was unclear.');

  agreeGrid(form, 'Q90-Q93. Please rate the following statements', [
    'Q90. I understood the architecture summary I was given.',
    'Q91. I could explain the main idea of this design to a classmate or colleague.',
    'Q92. Topics such as governance of AI access to health data should be part of health informatics education in Nepal.',
    'Q93. I feel adequately prepared to evaluate a design of this kind.'
  ]);

  mc(form, 'Q94. Which part of the material was hardest to understand?',
     ['The problem being described',
      'The Model Context Protocol and how AI assistants connect',
      'The proposed components and how they fit together',
      'The security and privacy concepts',
      'The risk levels applied to different functions',
      'Nothing was difficult',
      'Other'], true);

  longText(form, 'Q95. (Optional) What would have helped you understand the material better?', false);

  // =========================================================== SECTION N
  page(form, 'Section N. Overall assessment', 'Everyone answers this section.');

  mc(form, 'Q96. Overall, how would you assess the proposed architecture?',
     ['Not viable', 'Viable with major changes', 'Viable with minor changes',
      'Viable as described', 'Cannot judge'], true);

  mc(form, 'Q97. If you were advising on whether to allow an AI assistant to access a health system in ' +
           'Nepal, would controls of this kind change your advice?',
     ['Yes', 'No', 'Unsure'], true);

  longText(form, 'Q98. Please briefly explain your answer to Q97.', true);

  agreeGrid(form, 'Q99-Q100. Please rate the following statements', [
    'Q99. This research addresses a problem worth investigating.',
    'Q100. The findings of this research would be useful to people working in digital health in Nepal.'
  ]);

  mc(form, 'Q101. Would you be willing to review a later version of this work?',
     ['Yes', 'No'], true);

  // =========================================================== SECTION O
  page(form, 'Section O. Open feedback',
    'Everyone answers this section. You may answer in English or Nepali.');

  longText(form, 'Q102. What do you consider the strongest aspect of the proposed approach?', true);
  longText(form, 'Q103. What do you consider its weakest aspect, or where would you expect it to fail first?', true);
  longText(form, 'Q104. If you could change one thing about the design, what would it be?', true);
  longText(form, 'Q105. (Optional) Is there anything else you would like to add?', false);

  // ---------------------------------------------------------- branching
  // Set last, because navigation targets must exist before they can be referenced.
  q1.setChoices([
    q1.createChoice('Bachelor\'s student, health informatics or related program, Kathmandu University', pgB),
    q1.createChoice('Master\'s student, health informatics or related program, Kathmandu University', pgB),
    q1.createChoice('Master\'s student, health informatics or related program, Pokhara University', pgB),
    q1.createChoice('Digital health professional working in an organization in Nepal', pgC),
    q1.createChoice('Both a student and working in digital health', pgB),
    q1.createChoice('Other', pgD)
  ]);

  qBend.setChoices([
    qBend.createChoice('Yes - continue to the professional section', pgC),
    qBend.createChoice('No - skip the professional section', pgD)
  ]);

  // Section B falls through to its routing question; Section C continues to D.
  pgB.setGoToPage(FormApp.PageNavigationType.CONTINUE);
  pgC.setGoToPage(FormApp.PageNavigationType.CONTINUE);

  Logger.log('Done. Items on form: ' + form.getItems().length);
  Logger.log('Edit URL: ' + form.getEditUrl());
  Logger.log('Live URL: ' + form.getPublishedUrl());
}

/**
 * Optional: verify the build. Run after buildQuestionnaire and read the log.
 */
function verifyQuestionnaire() {
  const form = FormApp.openById(FORM_ID);
  const items = form.getItems();
  let grids = 0, pages = 0;
  items.forEach(function (it) {
    const t = it.getType();
    if (t === FormApp.ItemType.PAGE_BREAK) pages++;
    if (t === FormApp.ItemType.GRID) grids++;
  });
  Logger.log('Total items: ' + items.length);
  Logger.log('Page breaks (sections): ' + pages);
  Logger.log('Grid questions: ' + grids);
  Logger.log('Collect email: ' + form.collectsEmail() + '  (must be false for anonymity)');
  Logger.log('Progress bar: ' + form.hasProgressBar());
}


// ---------------------------------------------------------------- helpers

/**
 * Guard: these helpers are called by buildQuestionnaire and are never run on
 * their own. If one is selected in the Apps Script "Run" dropdown by mistake,
 * this produces a readable message instead of a TypeError.
 */
function assertForm(form, fnName) {
  if (!form || typeof form.addPageBreakItem !== 'function') {
    throw new Error(
      'Do not run "' + fnName + '" directly. It is a helper.\n' +
      'Select "buildQuestionnaire" in the function dropdown at the top of the ' +
      'editor, then click Run.'
    );
  }
}


function page(form, title, help) {
  assertForm(form, 'page');
  const p = form.addPageBreakItem().setTitle(title);
  if (help) p.setHelpText(help);
  return p;
}

function header(form, title, help) {
  assertForm(form, 'header');
  const h = form.addSectionHeaderItem().setTitle(title);
  if (help) h.setHelpText(help);
  return h;
}

/** Single-choice question. */
function mc(form, title, choices, required, help) {
  assertForm(form, 'mc');
  const i = form.addMultipleChoiceItem().setTitle(title).setChoiceValues(choices);
  i.setRequired(required !== false);
  if (help) i.setHelpText(help);
  return i;
}

/** Multiple-response question. min = minimum selections required. */
function cb(form, title, choices, required, min, help) {
  assertForm(form, 'cb');
  const i = form.addCheckboxItem().setTitle(title).setChoiceValues(choices);
  i.setRequired(required !== false);
  i.setHelpText(help || 'Select all that apply.');
  if (min) {
    i.setValidation(
      FormApp.createCheckboxValidation()
        .setHelpText('Please select at least ' + min + '.')
        .requireSelectAtLeast(min)
        .build()
    );
  }
  return i;
}

/** Likert grid on the agreement scale. rows = array of statements. */
function agreeGrid(form, title, rows, help) {
  assertForm(form, 'agreeGrid');
  const g = form.addGridItem()
    .setTitle(title)
    .setRows(rows)
    .setColumns(AGREE)
    .setRequired(true);
  g.setHelpText(help || 'Select one option per statement. "Cannot judge" is a valid answer.');
  // setRequired(true) already obliges an answer in every row; no extra validation needed.
  return g;
}

/** Familiarity grid on the 4-point scale. */
function famGrid(form, title, rows, help) {
  assertForm(form, 'famGrid');
  const g = form.addGridItem()
    .setTitle(title)
    .setRows(rows)
    .setColumns(FAMILIAR)
    .setRequired(true);
  g.setHelpText(help || 'Select one option per topic. There is no expectation of familiarity with all of these.');
  return g;
}

/** Short free text. */
function shortText(form, title, required, help) {
  assertForm(form, 'shortText');
  const i = form.addTextItem().setTitle(title);
  i.setRequired(required === true);
  if (help) i.setHelpText(help);
  return i;
}

/** Long free text. */
function longText(form, title, required, help) {
  assertForm(form, 'longText');
  const i = form.addParagraphTextItem().setTitle(title);
  i.setRequired(required === true);
  i.setHelpText(help || 'You may answer in English or Nepali.');
  return i;
}
