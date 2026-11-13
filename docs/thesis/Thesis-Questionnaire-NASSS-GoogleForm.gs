/**
 * Builds the NASSS-structured thesis questionnaire as a NEW Google Form.
 *
 * This script creates its own form. It never opens or changes the form used by
 * Thesis-Questionnaire-GoogleForm.gs, so responses already collected there are safe.
 *
 * HOW TO RUN
 *   1. Go to script.google.com and create a new project.
 *   2. Paste this entire file and save.
 *   3. Select the function "buildNassQuestionnaire" and click Run.
 *   4. Authorize when prompted (first run only).
 *   5. Open the Execution log for the edit and live URLs.
 *
 * Replace every [TO BE COMPLETED] before sharing the live URL.
 */

const AGREE = [
  '1 - Strongly disagree',
  '2 - Disagree',
  '3 - Neither agree nor disagree',
  '4 - Agree',
  '5 - Strongly agree',
  'Cannot judge'
];

const FAMILIAR = ['None', 'Heard of it', 'Know basics', 'Can use or explain'];

const COMPLEXITY = [
  'Simple - few parts, predictable',
  'Complicated - many parts, but manageable',
  'Complex - uncertain and hard to predict',
  'Cannot judge'
];

// Item codes are printed in each title so that the response sheet can be matched
// to the item map in the paper version. Items are grouped by NASSS domain.
const SECTIONS = [
  {
    title: 'Domain 1. The condition (the problem)',
    help: 'How real and how serious is the problem this design addresses?',
    items: [
      { type: 'grid', title: 'Please rate the following statements', rows: [
        'C1. Health data in Nepal is fragmented across systems that do not exchange information easily.',
        'C2. If an AI assistant connects to a health system using one shared administrator account, it becomes impossible to tell which person requested which data.',
        'C3. Returning a patient\'s complete record when only two or three facts are needed is a privacy problem.',
        'C4. Text written inside a patient record could be used to influence an AI assistant\'s behavior.',
        'C5. Standard measures such as encryption, passwords and firewalls are sufficient to manage the risks described.'
      ]},
      { type: 'mc', required: true,
        title: 'C6. In integrations you know of, how is the login account for connecting an external tool to a health system usually configured?',
        choices: ['A separate account for each individual user',
                  'One shared account with limited permissions',
                  'One shared account with administrator or superuser permissions',
                  'It varies considerably between integrations',
                  'Do not know'] },
      { type: 'mc', required: true,
        title: 'C7. Of the four problems described, which would concern you most in practice?',
        choices: ['Access no longer being decided for each individual user',
                  'Permissions not being limitable to what is actually needed',
                  'More data being returned than the task requires',
                  'The audit record not identifying the responsible person',
                  'Cannot judge'] }
    ]
  },
  {
    title: 'Domain 2. The technology',
    help: 'Would the design work, and would it work with the systems used in Nepal?',
    items: [
      { type: 'grid', title: 'Please rate the following statements', rows: [
        'T1. The components described address the problems identified.',
        'T2. Grouping functions into risk levels is a reasonable way to apply different degrees of control.',
        'T3. A layer of this kind could work with DHIS2 as it is used in Nepal.',
        'T4. The approach would be compatible with FHIR-based clinical systems.',
        'T5. The added complexity of this layer creates reliability risks that outweigh its benefits.'
      ]},
      { type: 'mc', required: true,
        title: 'T6. Which single component do you think would deliver the most benefit?',
        choices: ['Identity layer - establishing who is actually asking',
                  'Policy component - deciding each request against role, scope and purpose',
                  'Request gate - enforcing the decision',
                  'Approval step - human consent before consequential operations',
                  'Credential broker - avoiding shared administrator accounts',
                  'Response gate - limiting returned data and marking it as data, not instruction',
                  'Audit record - recording both allowed and refused requests',
                  'Cannot judge'] },
      { type: 'mc', required: true,
        title: 'T7. Retrieved data can be marked as "data, not instruction". If AI clients are not required to respect that marking, how much protection does it give?',
        choices: ['None', 'Little', 'Moderate', 'Substantial', 'Cannot judge'] }
    ]
  },
  {
    title: 'Domain 3. The value proposition',
    help: 'Is the design worth what it costs, and to whom?',
    items: [
      { type: 'grid', title: 'Please rate the following statements', rows: [
        'V1. A system of this kind would be useful in health settings in Nepal.',
        'V2. Applying these controls once in a middle layer is better than building them separately into every health system.',
        'V3. The benefits of this layer would justify the cost of building and running it.',
        'V4. The design is more complex than the problem justifies.'
      ]},
      { type: 'mc', required: true,
        title: 'V5. What proportion of legitimate work being blocked, or returned with information missing, would be the maximum acceptable in health service use?',
        choices: ['0% - blocking legitimate work is never acceptable', 'Less than 1%', 'Less than 5%',
                  'Less than 10%', 'It depends', 'Cannot judge'] },
      { type: 'mc', required: true,
        title: 'V6. How much additional response time per request would be acceptable in exchange for these controls?',
        choices: ['Less than 50 milliseconds', 'Less than 200 milliseconds', 'Less than 500 milliseconds',
                  'Less than 1 second', 'It depends on the operation', 'Cannot judge'] }
    ]
  },
  {
    title: 'Domain 4. The adopters (staff, patients and carers)',
    help: 'Would the people affected accept it and work with it?',
    items: [
      { type: 'grid', title: 'Please rate the following statements', rows: [
        'D1. The controls described would be understandable to the staff who have to work within them.',
        'D2. Requiring human approval before writing data would be accepted by front-line health workers in Nepal.',
        'D3. These controls would noticeably slow down routine work.',
        'D4. Staff would look for workarounds, such as sharing accounts, if these controls got in the way of their work.',
        'D5. Where an AI assistant supports a decision, the health worker should be able to see which data it was given and which it was refused.'
      ]},
      { type: 'long', required: true, title: 'D6. Which aspect of this design would be most burdensome in day-to-day use?' }
    ]
  },
  {
    title: 'Domain 5. The organization',
    help: 'Could organizations in Nepal adopt and run it?',
    items: [
      { type: 'grid', title: 'Please rate the following statements', rows: [
        'O1. Organizations in Nepal are currently prepared to manage the risks of AI assistants accessing health data.',
        'O2. Organizations in Nepal have staff with the skills to operate a layer of this kind.',
        'O3. The work of maintaining the permission rules would be manageable for organizations in Nepal.',
        'O4. Writing an audit record for every request would be sustainable on the infrastructure available in Nepal.',
        'O5. The organization deploying such a layer, rather than the software supplier, should be accountable for its permission rules.'
      ]},
      { type: 'mc', required: true,
        title: 'O6. Who should be responsible for maintaining the rules that decide who may do what?',
        choices: ['Facility or hospital IT staff', 'The national HMIS or eHealth team',
                  'A data protection or governance officer', 'Clinical leadership',
                  'Shared between several of these', 'Cannot judge'] }
    ]
  },
  {
    title: 'Domain 6. The wider system',
    help: 'Do law, policy, standards and funding in Nepal support it?',
    items: [
      { type: 'grid', title: 'Please rate the following statements', rows: [
        'W1. Existing law and policy in Nepal would require controls of this kind before an AI assistant could access patient data.',
        'W2. Existing law and policy in Nepal give clear enough guidance for a deployment of this kind.',
        'W3. National leadership on standards would be needed before organizations adopted a layer of this kind.',
        'W4. Controls of this kind should be part of the Model Context Protocol itself rather than left to each developer.'
      ]},
      { type: 'mc', required: true,
        title: 'W5. In your view, what is the biggest barrier to health data interoperability in Nepal?',
        choices: ['Technical capacity and infrastructure', 'Funding', 'Governance, policy and coordination',
                  'Workforce skills and training', 'Slow adoption of standards', 'Do not know'] },
      { type: 'cb', required: true,
        title: 'W6. Which requirements do you think would apply to a deployment of this kind in Nepal?',
        choices: ['National data protection law', 'Health sector regulation or ministry directives',
                  'Institutional or hospital policy', 'Donor or implementing partner requirements',
                  'None that I am aware of', 'Do not know'] }
    ]
  },
  {
    title: 'Domain 7. Embedding and adaptation over time',
    help: 'Could it last and keep working as things change?',
    items: [
      { type: 'grid', title: 'Please rate the following statements', rows: [
        'E1. A mode in which the AI assistant can only read and never write data would be the right default for early deployments.',
        'E2. A layer of this kind should be piloted in one program before wider use.',
        'E3. Permission rules could be kept up to date as staff, roles and programs change.',
        'E4. The layer could be kept working as AI models and the protocol change.',
        'E5. Organizations could sustain this layer after any initial project funding ends.'
      ]}
    ]
  },
  {
    title: 'Section 8. Complexity and overall assessment',
    help: 'NASSS rates each domain by how complex it would be. Please give your overall view.',
    items: [
      { type: 'complexity', title: 'X1-X7. How complex would each area be for this design in Nepal?', rows: [
        'X1. The condition (the problem)',
        'X2. The technology',
        'X3. The value proposition',
        'X4. The adopters',
        'X5. The organization',
        'X6. The wider system',
        'X7. Embedding and adaptation over time'
      ]},
      { type: 'mc', required: true, title: 'X8. Overall, how would you assess the proposed architecture?',
        choices: ['Not viable', 'Viable with major changes', 'Viable with minor changes',
                  'Viable as described', 'Cannot judge'] },
      { type: 'mc', required: true,
        title: 'X9. If you were advising on allowing an AI assistant to access a health system in Nepal, would controls of this kind change your advice?',
        choices: ['Yes', 'No', 'Unsure'] },
      { type: 'long', required: true, title: 'X10. What is the strongest aspect of the proposed approach?' },
      { type: 'long', required: true, title: 'X11. Where would you expect it to fail first in Nepal?' },
      { type: 'long', required: false, title: 'X12. (Optional) If you could change one thing about the design, what would it be?' }
    ]
  }
];

function buildNassQuestionnaire() {
  const form = FormApp.create('NASSS Questionnaire: AI-Agent Access to Digital Health Systems in Nepal');

  form.setDescription(
    'A survey of health informatics students and digital health professionals in Nepal.\n\n' +
    'Researcher: RC Poudel, Master of Health Informatics, Kathmandu University  |  ' +
    'Supervisor: [TO BE COMPLETED]\n' +
    'Ethics approval reference: [TO BE COMPLETED]\n\n' +
    'Approximate completion time: 15 to 20 minutes.\n' +
    'Your responses are anonymous. You may answer open questions in English or Nepali.'
  );
  form.setCollectEmail(false);          // anonymity is promised in the consent section
  form.setLimitOneResponsePerUser(false);
  form.setProgressBar(true);
  form.setShuffleQuestions(false);
  form.setAllowResponseEdits(false);
  form.setPublishingSummary(false);
  form.setConfirmationMessage(
    'Thank you for completing this questionnaire. Your responses have been recorded anonymously ' +
    'and will be reported only in aggregate, with short anonymized quotations.'
  );

  addIntroduction(form);
  addProfile(form);
  SECTIONS.forEach(function (section) {
    form.addPageBreakItem().setTitle(section.title).setHelpText(section.help);
    section.items.forEach(function (item) { addItem(form, item); });
  });

  Logger.log('Done. Items on form: ' + form.getItems().length);
  Logger.log('Edit URL: ' + form.getEditUrl());
  Logger.log('Live URL: ' + form.getPublishedUrl());
}

function addIntroduction(form) {
  form.addSectionHeaderItem().setTitle('About the study').setHelpText(
    'Software that connects AI assistants to health information systems has become inexpensive to ' +
    'build. When an assistant logs in through one shared account, the health system sees that ' +
    'account rather than the person who made the request. Per-user permissions, scoping and audit ' +
    'trails can then be lost.\n\n' +
    'This research designs and evaluates a governance layer that restores four properties: access ' +
    'decided per user, permissions limited to what is needed, data limited to what the task ' +
    'requires, and an audit record identifying the responsible person.\n\n' +
    'We are asking what would help or hinder this design in Nepal. The questions follow the NASSS ' +
    'framework (Non-adoption, Abandonment, Scale-up, Spread and Sustainability), which looks at ' +
    'seven areas that shape whether health technology succeeds. Please read the architecture ' +
    'summary first.\n\n' +
    'This is not a validation of the software. Your answers are reported as informed opinion.');

  form.addSectionHeaderItem().setTitle('Participant information').setHelpText(
    'Participation is voluntary. You may skip any question, and you may withdraw without giving a ' +
    'reason until [TO BE COMPLETED].\n\n' +
    'Students: this is not part of any course and has no effect on your grades or academic standing.\n\n' +
    'Professionals: you are giving your personal judgment, not a statement for your organization.\n\n' +
    'Responses are anonymous and email addresses are not collected. Reporting uses aggregated ' +
    'results and short anonymized quotations.\n\n' +
    'Do not describe any patient record, name your employer\'s systems, or describe an incident.\n\n' +
    'Data is stored at [TO BE COMPLETED] and kept until [TO BE COMPLETED]. The data controller is ' +
    '[TO BE COMPLETED]. Contact: [TO BE COMPLETED].');

  form.addCheckboxItem()
    .setTitle('Consent - please confirm all five statements to take part')
    .setChoiceValues([
      'I have read and understood the participant information.',
      'I have had the opportunity to ask questions about the study.',
      'I understand that participation is voluntary and that I may skip questions or withdraw before the stated date.',
      'I understand that participation has no effect on my grades, academic standing or employment, and that short anonymized quotations may be published.',
      'I consent to take part in this study.'
    ])
    .setRequired(true)
    .setValidation(
      FormApp.createCheckboxValidation()
        .setHelpText('All five statements must be confirmed in order to take part.')
        .requireSelectExactly(5)
        .build()
    );

  form.addSectionHeaderItem().setTitle('How to answer').setHelpText(
    'Rating items use this scale: 1 Strongly disagree, 2 Disagree, 3 Neither agree nor disagree, ' +
    '4 Agree, 5 Strongly agree, or Cannot judge.\n\n' +
    'Some statements are favorable to the proposal and others are unfavorable, so please read each ' +
    'one carefully. Cannot judge is a useful answer. You may answer open questions in English or Nepali.');
}

function addProfile(form) {
  form.addPageBreakItem().setTitle('Section A. Respondent profile')
    .setHelpText('These seven questions help interpret your answers.');

  [
    { type: 'mc', required: true, title: 'A1. Which best describes you?',
      choices: ['Student only', 'Digital health professional only',
                'Both a student and a professional', 'Other'] },
    { type: 'mc', required: true, title: 'A2. What is your main academic background?',
      choices: ['Computer science, IT or software engineering',
                'Medicine, nursing, pharmacy or allied health',
                'Public health', 'Management or social sciences', 'Other'] },
    { type: 'mc', required: true,
      title: 'A3. How many years have you worked in digital health or health information systems?',
      choices: ['None', 'Less than 2', '2 to 5', '6 to 10', 'More than 10'] },
    { type: 'mc', required: true,
      title: 'A4. Have you had practical exposure to a health information system in actual use?',
      choices: ['Yes, substantial', 'Yes, limited', 'No'] },
    { type: 'cb', required: true, title: 'A5. Which materials did you review before starting?',
      choices: ['The architecture summary', 'The recorded demonstration', 'Neither'] },
    { type: 'familiar', title: 'A6. How familiar are you with each topic?', rows: [
      'DHIS2', 'HL7 FHIR', 'Model Context Protocol (MCP)', 'Large language models and AI agents',
      'Authentication and authorization', 'Data protection law applicable in Nepal'
    ]},
    { type: 'grid', title: 'A7. Please rate the following statement', rows: [
      'A7. I understood the architecture summary well enough to answer the questions that follow.'
    ]}
  ].forEach(function (item) { addItem(form, item); });
}

function addItem(form, item) {
  switch (item.type) {
    case 'grid':       return addGrid(form, item.title, item.rows, AGREE);
    case 'familiar':   return addGrid(form, item.title, item.rows, FAMILIAR);
    case 'complexity': return addGrid(form, item.title, item.rows, COMPLEXITY);
    case 'mc':
      return form.addMultipleChoiceItem().setTitle(item.title)
        .setChoiceValues(item.choices).setRequired(item.required);
    case 'cb':
      return form.addCheckboxItem().setTitle(item.title)
        .setChoiceValues(item.choices).setRequired(item.required);
    case 'long':
      return form.addParagraphTextItem().setTitle(item.title).setRequired(item.required);
    default:
      throw new Error('Unknown item type: ' + item.type);
  }
}

function addGrid(form, title, rows, columns) {
  return form.addGridItem().setTitle(title).setRows(rows).setColumns(columns).setRequired(true);
}
