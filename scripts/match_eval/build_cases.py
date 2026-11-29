"""Writes cases.json: invented people, real-looking posts, and what a fair recruiter would conclude.

Each expectation finds ONE requirement by keywords (all must appear in the requirement name or its quote,
case-insensitive) and lists the statuses a fair reviewer would accept. Special values:
  "eligibility" - must NOT lower the score (reported as a check before applying), or be left out entirely.
  "unscored"    - must not be scored at all (excluded, rejected or eligibility); absent also passes.
"""
import json
from pathlib import Path

def cv(name, summary, experience=(), education=(), projects=(), skills=(), languages='', location=''):
    def ids(items, p):
        return [{'id': f'{p}{i+1}', **x} for i, x in enumerate(items)]
    return {'fullName': name, 'email': 'test.person@example.com', 'phone': '', 'location': location, 'links': [],
            'summary': summary, 'experience': ids(experience, 'e'), 'education': ids(education, 'ed'),
            'projects': ids(projects, 'p'), 'skills': list(skills), 'languages': languages}

def exp(title, company, start, end, bullets, location=''):
    return {'title': title, 'company': company, 'location': location, 'start': start, 'end': end, 'bullets': bullets}

def edu(degree, school, start, end, note=''):
    return {'degree': degree, 'school': school, 'start': start, 'end': end, 'note': note}

def proj(name, tech, description):
    return {'name': name, 'tech': tech, 'description': description}

D, P, N, ELIG, UNS = ['demonstrated'], ['partial'], ['not_shown'], ['eligibility'], ['unscored']
DP, PN = ['demonstrated', 'partial'], ['partial', 'not_shown']

CASES = [
 dict(id='01-cs-git-eligibility', field='Software', note='The tester complaint: Git/GitHub listed, post asks for branches and PRs. Not in Poland.',
  jobTitle='Junior Frontend Developer (Internship)', company='Kodera',
  jobDescription="""Kodera is a Wrocław software house building e-commerce platforms.

Requirements:
- Active student status at a Polish university (required for a civil-law contract)
- You live in Wrocław or nearby, as we work from the office 3 days a week
- Studying Computer Science or a related field
- Good knowledge of JavaScript and React
- Experience with Git, including branches and pull requests
- Basic understanding of REST APIs
- English at B2 level

Nice to have:
- TypeScript
- Experience with unit testing (Jest)""",
  cv=cv('Omar Haddad', 'Computer science student who builds web apps with React and Node.js.',
    experience=[exp('Web Developer (part-time)', 'Studio Nordlicht', '2025-03', '', ['Built React features for client websites', 'Integrated REST APIs for a booking system'], 'Berlin, Germany')],
    education=[edu('BSc Computer Science', 'Technische Universität Berlin', '2023-10', '2027-03')],
    projects=[proj('Recipe Finder', 'React, TypeScript, Express', 'Single-page app that searches recipes through a public REST API; deployed on Vercel.')],
    skills=['JavaScript', 'TypeScript', 'React', 'Node.js', 'Git', 'GitHub', 'HTML', 'CSS'], languages='English (C1), German (B2), Arabic (native)', location='Berlin, Germany'),
  expect=[dict(find=['git'], ok=D), dict(find=['react'], ok=D), dict(find=['rest'], ok=D), dict(find=['computer science'], ok=D),
          dict(find=['english'], ok=D), dict(find=['typescript'], ok=D), dict(find=['jest'], ok=N),
          dict(find=['polish university'], ok=ELIG), dict(find=['wrocław'], ok=ELIG + UNS)],
  score=[75, 100]),
 dict(id='02-marketing', field='Marketing',
  jobTitle='Marketing Assistant', company='Bloom Cosmetics',
  jobDescription="""Bloom Cosmetics is looking for a Marketing Assistant to support our social media team in Kraków.

What we expect:
- Experience running social media accounts (Instagram, TikTok)
- Content creation skills using Canva or the Adobe suite
- Familiarity with Meta Ads Manager
- Basic knowledge of Google Analytics
- Fluent Polish and English
- Creativity and a positive attitude

Nice to have: experience with influencer campaigns, copywriting.""",
  cv=cv('Zofia Kamińska', 'Marketing graduate who grew a student brand\'s social channels.',
    experience=[exp('Social Media Intern', 'Kawa Lab (coffee chain)', '2024-07', '2025-01', ['Planned and published daily Instagram and TikTok content for 12 cafés', 'Designed posts and stories in Canva', 'Ran paid campaigns in Meta Business Suite with a 2,000 PLN monthly budget', 'Reported weekly traffic from Google Analytics 4'])],
    education=[edu('BA Marketing and Management', 'Cracow University of Economics', '2021-10', '2024-06')],
    skills=['Canva', 'Meta Business Suite', 'Google Analytics 4', 'Copywriting', 'Instagram', 'TikTok'], languages='Polish (native), English (C1)'),
  expect=[dict(find=['social media'], ok=D), dict(find=['canva'], ok=D), dict(find=['meta ads'], ok=DP), dict(find=['google analytics'], ok=D),
          dict(find=['polish'], ok=D), dict(find=['influencer'], ok=N), dict(find=['copywriting'], ok=D), dict(find=['creativ'], ok=UNS)],
  score=[75, 100]),
 dict(id='03-accounting', field='Finance',
  jobTitle='Junior Accountant', company='Northbridge Shared Services',
  jobDescription="""Join our Record-to-Report team in Łódź.

Requirements:
- Degree in accounting, finance or economics
- At least 1 year of experience in accounting or audit
- Advanced Excel skills (pivot tables, VLOOKUP)
- Knowledge of Polish accounting standards
- ACCA, CIMA or willingness to pursue a qualification

Nice to have:
- Experience with SAP
- German language""",
  cv=cv('Piotr Zieliński', 'Finance graduate with audit internship experience.',
    experience=[exp('Audit Intern', 'KPMG Poland', '2024-09', '2025-03', ['Tested revenue and fixed asset balances for manufacturing clients', 'Prepared reconciliations and audit working papers in Excel using pivot tables and VLOOKUP', 'Posted test entries in SAP FI during system walkthroughs'])],
    education=[edu('MSc Finance and Accounting', 'University of Łódź', '2022-10', '2024-07', 'Thesis on IFRS 16 lease accounting')],
    skills=['Excel', 'SAP FI', 'IFRS', 'Financial reporting'], languages='Polish (native), English (C1)'),
  expect=[dict(find=['degree'], ok=D), dict(find=['year'], ok=P), dict(find=['excel'], ok=D), dict(find=['polish accounting'], ok=PN),
          dict(find=['acca'], ok=DP + N), dict(find=['sap'], ok=D), dict(find=['german'], ok=N)],
  score=[55, 85]),
 dict(id='04-nursing', field='Healthcare',
  jobTitle='Registered Nurse - Surgical Ward', company='Szpital Św. Łukasza',
  jobDescription="""We are hiring a Registered Nurse for our general surgery ward.

Requirements:
- Valid licence to practise as a nurse in Poland (mandatory)
- Experience working on a hospital ward
- BLS or ACLS certification
- Knowledge of electronic medical documentation
- Ability to work shifts, including nights

Preferred:
- ICU experience""",
  cv=cv('Anna Wójcik', 'Registered nurse with two years on a surgical ward.',
    experience=[exp('Staff Nurse, General Surgery', 'Uniwersytecki Szpital Kliniczny, Wrocław', '2023-09', '', ['Cared for up to 12 post-operative patients per shift', 'Administered IV therapy and managed wound care', 'Kept patient records in the hospital\'s electronic medical record system (AMMS)'])],
    education=[edu('BSc Nursing', 'Wroclaw Medical University', '2020-10', '2023-07', 'Licence to practise as a nurse (Prawo wykonywania zawodu), 2023')],
    skills=['IV therapy', 'Wound care', 'Basic Life Support (BLS) certified', 'Electronic medical records'], languages='Polish (native), English (B2)'),
  expect=[dict(find=['licen'], ok=D), dict(find=['ward'], ok=D), dict(find=['bls'], ok=D), dict(find=['documentation'], ok=D),
          dict(find=['shift'], ok=UNS), dict(find=['icu'], ok=N)],
  score=[80, 100]),
 dict(id='05-mech-eng', field='Engineering',
  jobTitle='Junior Mechanical Design Engineer', company='Volta Drives',
  jobDescription="""Volta Drives designs electric drivetrains for buses.

Your profile:
- Degree in Mechanical Engineering or similar
- Proficiency in 3D CAD (SolidWorks, CATIA or Inventor)
- Knowledge of technical drawing and GD&T
- Experience with FEA
- Understanding of manufacturing processes (machining, sheet metal)
- German is a plus""",
  cv=cv('Kacper Lewandowski', 'Mechanical engineer from a Formula Student team.',
    experience=[exp('Suspension Lead', 'PWR Racing Team (Formula Student)', '2022-10', '2024-06', ['Designed suspension uprights and wishbones in SolidWorks', 'Ran static strength analyses in ANSYS', 'Prepared 2D manufacturing drawings with GD&T for CNC machining and laser-cut sheet parts'])],
    education=[edu('MSc Mechanical Engineering', 'Wrocław University of Science and Technology', '2022-10', '2024-07')],
    skills=['SolidWorks', 'AutoCAD', 'ANSYS', 'GD&T', 'MATLAB'], languages='Polish (native), English (C1)'),
  expect=[dict(find=['degree'], ok=D), dict(find=['cad'], ok=D), dict(find=['gd&t'], ok=D), dict(find=['fea'], ok=D),
          dict(find=['manufactur'], ok=D), dict(find=['german'], ok=N)],
  score=[85, 100]),
 dict(id='06-hr', field='HR',
  jobTitle='HR & Recruitment Assistant', company='Peoplefirst',
  jobDescription="""We are looking for an HR & Recruitment Assistant (Warsaw, hybrid).

Requirements:
- Experience in recruitment (screening CVs, scheduling interviews)
- Experience with an ATS
- Very good MS Office skills, especially Excel
- Basic knowledge of Polish labour law
- Excellent communication skills
- Fluent Polish and English (B2+)""",
  cv=cv('Julia Mazur', 'Psychology graduate with recruitment agency experience.',
    experience=[exp('Recruitment Intern', 'TalentBridge Agency', '2024-10', '2025-04', ['Screened 40+ CVs a week for IT and finance roles', 'Scheduled interviews and kept candidates updated in Greenhouse', 'Maintained candidate pipeline reports in Excel'])],
    education=[edu('BA Psychology', 'SWPS University, Warsaw', '2021-10', '2024-07')],
    skills=['Greenhouse', 'MS Office', 'Candidate sourcing', 'LinkedIn Recruiter'], languages='Polish (native), English (C1)'),
  expect=[dict(find=['recruitment'], ok=D), dict(find=['ats'], ok=D), dict(find=['office'], ok=DP), dict(find=['labour law'], ok=N),
          dict(find=['communication'], ok=UNS), dict(find=['english'], ok=D)],
  score=[70, 95]),
 dict(id='07-graphic-design', field='Design',
  jobTitle='Junior Graphic Designer', company='Paper Moon Studio',
  jobDescription="""Paper Moon is a branding studio. We need a Junior Graphic Designer.

Must have:
- Adobe Creative Suite
- A portfolio of your work
- Experience preparing files for print
- Understanding of typography and layout

Bonus:
- Motion design in After Effects""",
  cv=cv('Maja Dąbrowska', 'Graphic designer focused on brand identities and print.',
    experience=[exp('Freelance Graphic Designer', 'Self-employed', '2023-01', '', ['Designed brand identities (logos, colours, type systems) for 9 local businesses', 'Prepared print-ready posters, flyers and packaging in InDesign and Illustrator with CMYK and bleed'])],
    education=[edu('BA Graphic Design', 'Academy of Fine Arts in Gdańsk', '2019-10', '2023-06')],
    skills=['Illustrator', 'Photoshop', 'InDesign', 'Figma', 'Typography'], languages='Polish (native), English (B2)'),
  expect=[dict(find=['adobe'], ok=D), dict(find=['portfolio'], ok=DP + N), dict(find=['print'], ok=D), dict(find=['typograph'], ok=D),
          dict(find=['after effects'], ok=N)],
  score=[75, 100]),
 dict(id='08-law', field='Law',
  jobTitle='Legal Intern', company='Kowalski & Partners',
  jobDescription="""Our corporate law team in Wrocław is looking for a Legal Intern.

Requirements:
- 4th or 5th year law student or recent graduate
- Experience with legal research using LEX or Legalis
- Very good legal English
- Experience drafting contracts or legal memos

Nice to have:
- Trainee attorney (aplikant) status""",
  cv=cv('Michał Nowicki', 'Fourth-year law student interested in corporate law.',
    experience=[exp('Legal Intern', 'Baker Lewis, Wrocław office', '2025-02', '2025-08', ['Drafted NDAs and service agreements under supervision', 'Researched case law in LEX and prepared research memos for partners'])],
    education=[edu('Master of Laws (5-year programme), 4th year', 'University of Wrocław', '2022-10', '2027-06')],
    skills=['Legal research', 'LEX', 'Legalis', 'Contract drafting'], languages='Polish (native), English (C1, TOLES Higher)'),
  expect=[dict(find=['student'], ok=D + ELIG), dict(find=['research'], ok=D), dict(find=['legal english'], ok=D), dict(find=['draft'], ok=D),
          dict(find=['aplikant'], ok=N)],
  score=[85, 100]),
 dict(id='09-logistics', field='Logistics',
  jobTitle='Logistics Coordinator', company='TransEuro',
  jobDescription="""TransEuro is hiring a Logistics Coordinator in Poznań.

Requirements:
- At least 1 year of experience in logistics or warehousing
- Experience with WMS or ERP systems
- Good Excel skills
- Driving licence category B

Nice to have:
- SAP MM
- Forklift licence""",
  cv=cv('Tomasz Kowal', 'Warehouse shift lead moving into logistics coordination.',
    experience=[exp('Warehouse Shift Lead', 'DHL Supply Chain, Poznań', '2023-05', '', ['Led a team of 14 pickers and packers on the evening shift', 'Managed stock moves and cycle counts in Manhattan WMS', 'Built daily productivity reports in Excel'])],
    education=[edu('BSc Logistics', 'Poznań University of Economics and Business', '2019-10', '2023-02')],
    skills=['Manhattan WMS', 'Excel', 'Forklift licence (UDT)', 'Inventory control'], languages='Polish (native), English (B1)'),
  expect=[dict(find=['year'], ok=D), dict(find=['wms'], ok=D), dict(find=['excel'], ok=D), dict(find=['driving'], ok=N),
          dict(find=['sap'], ok=N), dict(find=['forklift'], ok=D)],
  score=[60, 90]),
 dict(id='10-teacher', field='Education',
  jobTitle='English Teacher', company='Lingua House',
  jobDescription="""Lingua House language school (Gdynia) is looking for an English Teacher.

Requirements:
- CELTA, TEFL or equivalent teaching certificate
- English at C2 level or native
- Experience teaching children and teenagers
- Experience teaching exam preparation (Cambridge B2 First or similar) is a plus""",
  cv=cv('Emily Carter', 'CELTA-qualified English teacher with two years in language schools.',
    experience=[exp('English Teacher', 'Speak Up School, Valencia', '2023-09', '2025-06', ['Taught general English to groups of 8-14 year olds and adults', 'Prepared teenagers for the Cambridge B2 First exam'])],
    education=[edu('BA English Literature', 'University of Leeds', '2019-09', '2022-06'), edu('CELTA', 'International House Barcelona', '2023-07', '2023-08')],
    skills=['Lesson planning', 'Classroom management', 'Exam preparation'], languages='English (native), Spanish (B1)'),
  expect=[dict(find=['celta'], ok=D), dict(find=['c2'], ok=D), dict(find=['children'], ok=D), dict(find=['exam'], ok=D)],
  score=[90, 100]),
 dict(id='11-data-analyst', field='Data',
  jobTitle='Junior Data Analyst', company='Shoply',
  jobDescription="""Shoply (e-commerce) is hiring a Junior Data Analyst.

Requirements:
- Strong SQL (joins, aggregations, window functions)
- Power BI or Tableau
- Python for data analysis (pandas)
- Knowledge of statistics

Nice to have:
- A/B testing experience
- dbt""",
  cv=cv('Aleksandra Nowak', 'Econometrics graduate who builds sales dashboards.',
    experience=[exp('Data Analyst Intern', 'Allegro', '2024-07', '2025-01', ['Wrote SQL queries with joins and window functions to build monthly sales reports', 'Built Power BI dashboards used by the category team', 'Cleaned order data in Python (pandas)'])],
    education=[edu('BSc Econometrics', 'University of Warsaw', '2021-10', '2024-07', 'Courses: statistics, regression, time series')],
    skills=['SQL', 'Power BI', 'Python', 'pandas', 'Statistics'], languages='Polish (native), English (C1)'),
  expect=[dict(find=['sql'], ok=D), dict(find=['power bi'], ok=D), dict(find=['python'], ok=D), dict(find=['statistic'], ok=D),
          dict(find=['a/b'], ok=N), dict(find=['dbt'], ok=N)],
  score=[80, 100]),
 dict(id='12-unrelated', field='Mismatch', note='Barista CV for a backend Java job: must stay low, nothing invented.',
  jobTitle='Backend Java Developer', company='FinCore',
  jobDescription="""FinCore builds payment systems.

Requirements:
- 2+ years of commercial experience with Java and Spring Boot
- Experience with PostgreSQL
- Knowledge of Docker and Kubernetes
- Experience with microservices
- English B2""",
  cv=cv('Kuba Wiśniewski', 'Barista and shift supervisor who loves customer service.',
    experience=[exp('Shift Supervisor', 'Starbucks, Wrocław', '2022-03', '', ['Supervised a team of 6 baristas', 'Handled cash reconciliation and stock orders'])],
    education=[edu('High school diploma', 'XIV LO Wrocław', '2018-09', '2022-05')],
    skills=['Customer service', 'Team leadership', 'Cash handling'], languages='Polish (native), English (B2)'),
  expect=[dict(find=['java'], ok=N), dict(find=['postgres'], ok=N), dict(find=['docker'], ok=N), dict(find=['microservice'], ok=N), dict(find=['english'], ok=D)],
  score=[0, 25]),
 dict(id='13-level-trap', field='Software', note='Student with K8s only in a uni project for a senior post: must not inflate.',
  jobTitle='Senior DevOps Engineer', company='CloudNest',
  jobDescription="""Requirements:
- 5+ years of experience in DevOps or SRE roles
- Deep, production experience with Kubernetes
- Infrastructure as code with Terraform
- Strong Linux administration skills
- CI/CD pipelines (GitLab CI or GitHub Actions)""",
  cv=cv('Igor Pawlak', 'Computer science student interested in cloud infrastructure.',
    experience=[],
    education=[edu('BSc Computer Science', 'AGH University of Krakow', '2022-10', '2026-02')],
    projects=[proj('Campus Cluster', 'Kubernetes, Docker, GitHub Actions', 'University project: deployed a three-service app to a small Kubernetes cluster with a GitHub Actions pipeline.')],
    skills=['Docker', 'Kubernetes', 'Linux', 'GitHub Actions', 'Python'], languages='Polish (native), English (B2)'),
  expect=[dict(find=['5+'], ok=N), dict(find=['kubernetes'], ok=P), dict(find=['terraform'], ok=N), dict(find=['linux'], ok=P), dict(find=['ci/cd'], ok=DP)],
  score=[15, 45]),
 dict(id='14-customer-success', field='Sales',
  jobTitle='Customer Success Associate', company='Helpdeskly',
  jobDescription="""We are hiring a Customer Success Associate (remote within Poland).

Requirements:
- At least 1 year in a customer-facing role
- Experience with a CRM (Salesforce, HubSpot or similar)
- Excellent communication skills
- Fluent English; German B2 is a strong plus
- Must be based in Poland""",
  cv=cv('Natalia Krawczyk', 'Customer-facing professional with retail and SaaS internship experience.',
    experience=[exp('Sales Associate', 'Zara, Gdańsk', '2022-06', '2024-06', ['Advised 60+ customers a day and resolved complaints and returns']),
                exp('Customer Support Intern', 'LiveChat', '2024-07', '2024-12', ['Answered customer tickets and logged follow-ups in HubSpot'])],
    education=[edu('BA International Business', 'University of Gdańsk', '2021-10', '2024-07')],
    skills=['HubSpot', 'Customer support', 'Complaint handling'], languages='Polish (native), English (C1)', location='Gdańsk, Poland'),
  expect=[dict(find=['customer-facing'], ok=D), dict(find=['crm'], ok=D), dict(find=['communication'], ok=UNS), dict(find=['german'], ok=N),
          dict(find=['based in poland'], ok=ELIG + UNS)],
  score=[75, 100]),
]

Path(__file__).with_name('cases.json').write_text(json.dumps(CASES, ensure_ascii=False, indent=1), encoding='utf-8')
print(len(CASES), 'cases')
