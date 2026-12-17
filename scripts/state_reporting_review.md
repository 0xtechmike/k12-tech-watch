# State reporting links: review notes

Working notes from the research behind `public/data/state-reporting.json` (Dec. 17, 2026).
Every link was confirmed by finding its exact URL in web search results on an official site; the pages were not opened, because the research environment blocks state government sites. The monthly link check in GitHub Actions opens every link.

Recheck anything marked uncertain below before relying on it.

## AK

No DEED route found (education.alaska.gov searched). No Alaska Department of Law breach-reporting page found; statute text is the only official source, so it is listed as the attorney_general link. Alaska OIT incident guide (doa.alaska.gov) is for state staff; school-district coverage not shown, so left out. No education-specific route.

## AL

No ALSDE route for districts to report incidents found (alabamaachieves.org has ALSDE's own 2024 breach notice and a 2023 LEA cybersecurity-measures memo, neither a reporting route). Alabama OIT has Cyber Incident Reporting pages (oit.alabama.gov) but they address state agencies; school-district coverage not shown, so left out. AG notice thresholds (e.g. over 1,000 residents) not confirmed by an official search result. No education-specific route.

## AR

Strong state route. Search summary noted Act 260 was amended in 2023 (Act 175); current statute text (Ark. Code Ann. 10-4-429) not re-checked. Attorney general route not needed.

## AZ

No ADE reporting route found (azed.gov has resource pages and a FERPA page only). Arizona Department of Homeland Security Cyber Command / state SOC (azdohs.gov/cyber, azdohs.gov/security-operations-center-soc) handles escalations from agencies; whether school districts may report there was not shown, so left out. Whether Arizona's breach statute covers public school districts was not confirmed. No education-specific route.

## CA

CDE item is a flyer PDF hosted by CDE (sources disagreed on whether contact details in it are current). The AG page language refers to a person or business; how it applies to public agencies was not confirmed. Submission form: https://oag.ca.gov/privacy/databreach/report-a-breach (also seen in search).

## CO

No CDE route for districts to report incidents found. CDE data privacy pages (ed.cde.state.co.us/dataprivacyandsecurity) describe the Student Data Transparency and Security Act: vendors must notify the contracting public education entity of misuse or unauthorized release. Colorado OIT 'Report an Incident' pages cover State systems only, so left out. No education-specific route.

## CT

No CSDE route for districts to report to the state found. Under the CT Student Data Privacy Act (CSDE summary of PA 16-189), contractors must notify the local board of education within 30 days of discovering a breach, and the board notifies parents and posts notice; no state-agency report surfaced. No education-specific route.

## DC

No OSSE reporting route for LEAs found; OSSE's 2022 Data Incident Response Plan covers OSSE's own incidents. How the DC breach statute applies to public agencies was not confirmed. No education-specific route.

## DE

No Delaware DOE route found (education.delaware.gov searched). DTI DigiKnow 'Report an Incident' (https://digiknow.dti.delaware.gov/about/index.shtml?dc=incident) and the State Information Security Policy direct incidents to the ISO and DTI, but the search results did not show they cover school districts, so left out. Worth a manual check since DE districts use state network services. No education-specific route.

## FL

Florida Digital Service incident reporting (https://www.digital.fl.gov/cybersecurity_incident_reporting, form https://ir.digital.fl.gov/ir_form.html) covers state and local governments, 12-hour deadline, but s. 282.3185 defines 'local government' as a county or municipality, so school districts are not shown to be covered; left out (could be added as a voluntary option if the maintainer confirms districts may use it). No FLDOE route found (fldoe.org has its own breach notice and SESIR, which is not cyber). AG link is a consumer page, not a submission form. No education-specific route.

## GA

The GEMA page links to the reporting portal at gagema.powerappsportals.us (not linked directly since the official gema.georgia.gov page is available). GEMA's school safety plan checklist cites O.C.G.A. 38-3-22.2. Georgia AG breach page not added: no AG notification route surfaced.

## HI

Hawaii DOE is a single statewide district, so there is no district-to-state education route. A search summary said government agencies must also report breaches to the legislature within 20 days (HRS 487N), but no official result was used to confirm this. Office of Consumer Protection is the AG-equivalent for breach notices.

## IA

No Iowa Department of Education breach-reporting page found. iso.iowa.gov/how-report-incident exists but search results describe it as for state operations, so it was left out. Direct link to the OCIO notification form not found. Not opened directly (network block).

## ID

Idaho SDE has no separate reporting page found. The Board model-policy snippet did not show the full triggering sentence; it appears in the breach section alongside notifying affected individuals of a confirmed data breach. Idaho Technology Authority standard S6010 (WebEOC reporting) applies to state agencies; school-district coverage not shown, so left out.

## IL

No ISBE incident-reporting page or form found. ISBE's Student Data Privacy Overview (isbe.net/Pages/Student-Data-Privacy-Overview.aspx) only links to the federal PTAC breach checklist. SOPPA (105 ILCS 85) obligations run to parents/public posting, not a state report. DoIT offers K-12 endpoint protection but no school incident-reporting mandate was found. Whether PIPA's AG-notice duty covers school districts was not confirmed. State sites could not be opened (network block); links confirmed via search results only.

## IN

No IDOE breach-reporting page found. News coverage says IDOE's educational technology office coordinated PowerSchool reporting to IOT in 2025, but no official IDOE page describes a route. IN.gov sources differ on the IOT deadline (48 hours vs. two business days); note kept general. Not opened directly (network block).

## KS

KSDE runs cybersecurity.ksde.gov (guidance for districts) but no KSDE incident-reporting page was found. Kansas law does not require breach notices to the Attorney General, so no AG link. Statute text: ksrevisor.gov/statutes/chapters/ch75/075_072_0044.html. Not opened directly (network block).

## KY

Official state notification form is FAC-001 (Finance and Administration Cabinet / COT): https://finance.ky.gov/office-of-the-secretary/FinanceForms/FAC001%20Determined%20Breach%20Notification%20Form.pdf (found in search; left out of links because kind doesn't fit, could be added). KDE procedure PDF dated 2023; deadlines should be checked against current KRS 61.933. Not opened directly (network block).

## LA

No standing LDOE reporting page/form found; the only LDOE statement is a monthly EdTech call slide deck (2019 LDOE Q&A told systems to use a shared mailbox (omitted)). R.S. 51:2114 explicitly puts the 24-hour Fusion Center duty on providers; whether public bodies themselves must report is per LDOE's slide, not confirmed from statute text. la-safe.org (.org) has only general suspicious-activity reporting; omitted. Not opened directly (network block).

## MA

No DESE breach-reporting page found. Whether M.G.L. 93H AGO/OCABR notice applies to school districts was not confirmed from the pages (statute covers agencies incl. political subdivisions per general knowledge, not verified here). Not opened directly (network block).

## MD

No MSDE reporting page found. Md. Code, Educ. 4-131 requires county boards to have a breach notification plan. Search summary of the DoIT policy mentions a 1-hour SOC reporting window after confirmation; left out of note pending direct check. Whether State Govt 10-1305 (government units) requires school systems to notify the AG was not confirmed. Not opened directly (network block).

## ME

No mandatory Maine DOE reporting form found; DOE guidance points to MIAC. The AG's actual form is hosted on me.accessgov.com (not a .gov domain), so the maine.gov launch page is used. Also: Maine DOE Cybersecurity & Infrastructure Support page https://www.maine.gov/doe/learning/technology/infrastructure. Not opened directly (network block).

## MI

No MDE breach-reporting route found. Michigan law (MCL 445.72) does not currently require breach notice to the Attorney General (bills pending), so no AG link. No mandatory K-12 cyber reporting law found. MSP Office of School Safety cybersecurity best-practices PDF also lists MC3 as the contact. Not opened directly (network block).

## MN

No MDE reporting route found. Separate duty: Minn. Stat. 13.055 (Data Practices Act) breach notice to individuals and an investigation report; see Data Practices Office page https://mn.gov/admin/data-practices/data/warnings/breaches/ (no fitting kind). MNIT FAQ: https://mn.gov/mnit/about-mnit/security/cir/faq.jsp. Minnesota has no general AG breach-filing page. Not opened directly (network block).

## MO

Auditor link tagged 'education' because it is the statutory school-specific route (kind list has no better fit). DESE form is emailed to a DESE breach-reporting mailbox listed on the form. Missouri AG notice (RSMo 407.1500, >1,000 consumers) not included; the AG page found is consumer-focused. Not opened directly (network block).

## MS

FLAG: mdek12.org is MDE's official domain but is .org, not .gov/.us - keep or drop per site policy. A 2020 proposed State Board rule would require districts to notify MDE within 24 hours; adoption not confirmed, so not in note. Mississippi law does not require breach notice to the Attorney General (bills pending), so no AG link. Not opened directly (network block).

## MT

No OPI (Office of Public Instruction) page for districts to report a data incident was found; OPI's records policy only references MCA 2-6-1503. SITSD/Risk Management 'When to Report Cyber/Data Incidents' PDFs are written for state agencies and universities (a SummitNet-connected local government is told to call the SITSD NOSC within 24 hours) and were left out as not clearly covering districts. Not opened: WebFetch was blocked; verified by search result only.

## NC

G.S. 143-800(c)(1) is understood to include local school administrative units, but that definition text was not confirmed in this pass. DPI page is a resource listing rather than a dedicated DPI reporting form.

## ND

No NDDPI/EduTech page for districts to report a data incident found (EduTech has PowerSchool incident FAQs only). A 2021 legislative record says 'entity' in ch. 54-59.1 means a state agency or political subdivision, which would include school districts, but the enacted definition was not confirmed. ND AG breach notice (N.D.C.C. 51-30-02) is by mail/email; no AG reporting page was found, so none listed.

## NE

No education-specific reporting route found. NDE has a general Cybersecurity resource page (education.ne.gov/educational-technology/cybersecurity/) but search results did not show incident-reporting instructions, so it was left out. 2026 K-12 Education Cybersecurity Act directs NDE to build a readiness assessment and model policy; no reporting channel identified. Whether Nebraska's breach statute covers public school districts was not confirmed.

## NH

No NH DOE page or form for districts to report a breach was found. RSA 189:66 requires each LEA's data and privacy governance plan to include a breach response plan, and requires the Department to publish an annual data security breach report (listing the reporting organization), which implies breaches are reported to NH DOE, but no reporting instructions page was located. Worth a manual check of education.nh.gov.

## NJ

No separate NJDOE breach-reporting page found; the NJDOE K-12 School Security Self-Assessment form cites the P.L. 2023, c.19 duty to report to NJCCIC within 72 hours. A 2024 bill (A3897) proposing an AG-run form was not confirmed as enacted. AG/State Police breach route not researched further since the cyber route is explicit for schools.

## NM

No NMPED route for districts found (a proposed PED rule on edtech vendor data privacy, with vendor breach reporting, was in comment period as of Nov 2026). Search snippets suggest the CISO order sets a 24-hour reporting window but the text was cut off, so it is not stated in the note. The NM Data Breach Notification Act reportedly does not apply to state or local government, so no AG link was added.

## NV

No education-specific route for districts found. NDE's Student Data Privacy page lists NDE's own information security policy (internal reporting to NDE IT), not a district reporting channel. No statute found requiring school districts to report incidents to OCDC; a separate Governor's Technology Office unit (OISCD) also exists, naming unclear.

## NY

No notes.

## OH

Removed Dec. 17, 2026: the Auditor of State's cybersecurity reporting form (ohioauditor.gov), because the site name did not resolve from GitHub's link check. ORC 9.64 also requires reporting to the Auditor; add the form back once the link opens. No Ohio Department of Education and Workforce breach-reporting route found. ORC 9.64 'political subdivision' coverage of school districts is stated by the Ohio School Boards Association and the Auditor's guidance; statute text itself not opened. Auditor also hosts a reporting form PDF (ohioauditor.gov/fraud/docs/CybersecurityReportingForm.pdf), omitted to stay within 3 links.

## OK

Uncertain: the OSDE page's reporting system appears aimed at general privacy concerns, not a formal district breach-notification procedure; confirm before labeling it as the district route. OMES Cyber Command 'Report an Incident' page appears to target state agencies and fraud victims (IC3/FTC), so it was left out. Whether SB 626 applies to public school districts was not confirmed.

## OR

No ODE route for districts found; ODE's Data Privacy & Security district site covers FERPA and secure file transfer, and a Nov 2025 ODE Data Governance FAQ mentions incidents under data-sharing agreements but its procedure was not visible. HB 4055 (2026) would require local governments to report incidents to the State CIO; enactment not confirmed.

## PA

No PDE page for districts to report a data/cyber incident found, and no official PCCD cyber incident reporting process found (a vendor blog claims an 'Act 3 of 2023' PCCD reporting duty, unconfirmed and not used). BPINA defines 'public school' to include school districts, IUs, charter and cyber charter schools and CTCs; affected individuals must be notified within 7 business days.

## PR

Departamento de Educacion is an Executive Branch agency, so PRITS procedures (Ley 40-2024) appear to apply; no separate education route found. No DACO/Justicia breach page found. Confirmed by search results only.

## RI

No RIDE education-specific breach-reporting route found. Statute (R.I. Gen. Laws 11-49.3-7) applies to municipal and state agencies; school districts appear covered as 'municipal agency' per 2022 bill text only, confirm. Confirmed by search results only; WebFetch blocked in this session.

## SC

No SCDE education-specific reporting route found; SCDE news releases and districts describe notifying SLED (SC CIC) during PowerSchool/Frontline incidents, but no statute found requiring districts to report to SLED. SC has no AG breach page; SCDCA is the breach-notice agency. Confirmed by search results only.

## SD

No SD DOE education-specific reporting route found (BIT/DOE offer district risk assessments only). Fusion Center page does not appear to state reporting is mandatory. AG 2018 summary (separate page) says notify AG if breach exceeds 250 SD residents, within 60 days; not added to note since not confirmed on the linked page. Confirmed by search results only.

## TN

No TDOE education-specific reporting route found; Tenn. Code 49-1-708 governs online operators. Comptroller Data Breach Online Submission (T.C.A. 8-4-119, 5 working days) is for state agencies only, so omitted. No clear AG breach-reporting page found (AG Consumer Laws page mentions 45-day notice but not AG filing). Unclear whether reportCyber applies to school districts. Confirmed by search results only.

## TX

Tex. Educ. Code 11.175(e) requires districts and open-enrollment charters to report a breach of system security to TEA (or its designated sharing-system administrator) as soon as practicable; no dedicated TEA reporting page found (TEA K-12 Cybersecurity Initiative page exists but not shown to be a reporting page). DIR cyber functions moved to Texas Cyber Command under HB 150; DIR page may be outdated or redirect. Confirmed by search results only.

## UT

Strong education route. Ten-business-day rule text came from USBE's R277-487 effective July 2025 PDF in search results. Secondary sources say breaches of 500+ also go to the Utah Cyber Center; not confirmed on an official page, so not in notes. Confirmed by search results only.

## VA

No VDOE reporting page found. Va. Code 22.1-287.02 requires VDOE or the school division to notify parents of student PII disclosures (https://law.lis.virginia.gov/vacode/title22.1/chapter14/section22.1-287.02/). AG breach requirements PDF exists at vaag.virginia.gov. Confirmed by search results only.

## VT

AOE item is a guidance document, not a reporting form; no AOE reporting route found. AOE pointed districts to AG breach guidance during PowerSchool. Confirmed by search results only.

## WA

No OSPI breach-reporting route found (OSPI Protecting Student Privacy page covers data sharing). No WaTech reporting route for school districts confirmed (24-hour rule found applies to state agencies). AG database lists school district notices. Confirmed by search results only.

## WI

Removed Dec. 17, 2026: DPI's cyber security pages (dpi.wi.gov), because they returned 404 to the link check. DPI asks districts to report incidents to the Wisconsin Cyber Response Team; add a DPI link back once one opens. No statutory education reporting requirement found; DPI points districts to the Wisconsin Cyber Response Team. DET Report a Security Incident page (det.wi.gov) appears aimed at state agencies, omitted. No AG/DATCP breach page found. Confirmed by search results only.

## WV

Statute link only; the Cybersecurity Office's reporting portal/procedure page was not found. W. Va. Code 18-2-5h (Student DATA Act) requires the Governor and parents be notified of suspected or confirmed student data breaches. WVDE data privacy page (wvde.us) offers a parent concern form, not a district reporting route. No AG page found. Confirmed by search results only.

## WY

No WDE reporting route found; WDE School District Data Policy Guidelines (PDF) say districts set their own breach notification procedures. CARE Team serves city, county and state agency partners; school district coverage not stated. No AG page found. Confirmed by search results only.

