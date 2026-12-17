"""Build and validate data/metadata/schemes_manifest.json from audited official sources."""

from __future__ import annotations

import json
from pathlib import Path

from app.backend.config import PROJECT_ROOT
from app.backend.schemas.scheme import SchemeDetail

VERIFIED_DATE = "2026-12-17"


def _doc(
    doc_id: str,
    scheme_id: str,
    name: str,
    source_type: str,
    url: str,
    local_file: str,
    pub_date: str | None,
    period: str | None,
    ver_status: str = "verified",
    notes: str = "",
) -> dict:
    return {
        "document_id": doc_id,
        "scheme_id": scheme_id,
        "source_document_name": name,
        "source_type": source_type,
        "official_source_url": url,
        "local_file_path": f"data/raw_documents/{local_file}",
        "publication_or_revision_date": pub_date,
        "date_last_verified": VERIFIED_DATE,
        "academic_year_or_period": period,
        "verification_status": ver_status,
        "source_notes": notes,
    }


def _rule(
    field: str,
    operator: str,
    value,
    label: str,
    description: str,
    source_ref: str,
    mandatory: bool = True,
    verified: bool = True,
) -> dict:
    return {
        "type": "rule",
        "field": field,
        "operator": operator,
        "value": value,
        "mandatory": mandatory,
        "label": label,
        "description": description,
        "source_reference": source_ref,
        "verified": verified,
    }


def _group(
    logic: str,
    conditions: list[dict],
    label: str,
    description: str,
    source_ref: str,
    mandatory: bool = True,
    verified: bool = True,
) -> dict:
    return {
        "type": "group",
        "logic": logic,
        "conditions": conditions,
        "mandatory": mandatory,
        "label": label,
        "description": description,
        "source_reference": source_ref,
        "verified": verified,
    }


def _req_doc(name: str, req_type: str, notes: str = "", source_ref: str = "") -> dict:
    return {
        "name": name,
        "requirement_type": req_type,
        "notes": notes,
        "source_reference": source_ref,
    }


def build_schemes() -> list[dict]:
    schemes = [
        # 1. PM-USP CSSS
        {
            "scheme_id": "central-pm-usp-csss",
            "scheme_name": "PM-USP Central Sector Scheme of Scholarship for College and University Students (CSSS)",
            "scheme_category": "Higher Education Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Department of Higher Education, Ministry of Education",
            "short_purpose": "Financial assistance for meritorious students from low-income families pursuing regular college/university degrees.",
            "overview": (
                "Under Pradhan Mantri Uchchatar Shiksha Protsahan (PM-USP) Yojana, CSSS awards up to 82,000 fresh "
                "scholarships per year based on Class XII Board results (50% earmarked for girls) to support day-to-day "
                "expenses in regular degree and professional courses."
            ),
            "benefits_summary": "Rs. 12,000/annum for the first 3 years of graduation; Rs. 20,000/annum for PG and 4th/5th year of professional/integrated courses (DBT).",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "2022-23 onwards (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 02-06-2026 to 31-12-2026 (verify live portal updates).",
            "key_conditions_summary": [
                "Above 80th percentile in Class XII Board examination",
                "Gross parental/family income up to Rs. 4,50,000 per annum",
                "Regular degree course in AISHE-listed institution (not distance/diploma)",
            ],
            "eligibility_summary": [
                "Must be above the 80th percentile of successful candidates in Class XII (10+2) in the relevant stream/board.",
                "Pursuing a regular degree course (not correspondence, distance mode, or diploma) at a recognized college/university.",
                "Gross parental/family income up to Rs. 4.5 lakh per annum (income certificate required for fresh applicants).",
                "Not availing any other merit scholarship, state scholarship, or fee waiver/reimbursement scheme.",
            ],
            "application_steps": [
                "Complete One-Time Registration (OTR) on the National Scholarship Portal (scholarships.gov.in).",
                "Select PM-USP Central Sector Scheme of Scholarship for College and University Students and submit online.",
                "Institute Nodal Officer (INO) and State Nodal Agency verify academic and income credentials (via DigiLocker/portal).",
                "Track DBT payment status on PFMS.",
            ],
            "documents_checklist": [
                _req_doc("Class XII Board marksheet", "officially_required", "Verified via DigiLocker/NSP", "CSSS Guidelines p.1, 3"),
                _req_doc("Family/Parental Income Certificate", "officially_required", "For fresh applicants (<= Rs. 4.5 lakh/yr)", "CSSS Guidelines p.2"),
                _req_doc("Aadhaar / OTR ID & Aadhaar-seeded bank account", "officially_required", "For DBT disbursement", "CSSS Guidelines p.3-4"),
                _req_doc("Caste / Category certificate", "conditional", "Required if claiming reserved category slot", "CSSS Guidelines p.2-3"),
                _req_doc("Disability certificate", "conditional", "Required if applying under PwD reservation", "CSSS Guidelines p.2"),
            ],
            "eligibility_rules": [
                _rule("annual_family_income", "less_than_or_equal", 450000, "Family income limit", "Gross parental/family income must be up to Rs. 4,50,000 per annum.", "CSSS Guidelines p.2"),
                _rule("education_level", "in", ["Undergraduate / Technical Degree", "Postgraduate"], "Regular degree course", "Must be pursuing a regular Graduate or Postgraduate degree course (diploma/distance excluded).", "CSSS Guidelines p.1-2"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be currently enrolled in a regular degree programme.", "CSSS Guidelines p.2"),
                _rule("previous_exam_percentage", "greater_than_or_equal", 80, "Board merit benchmark (80%+ proxy for 80th percentile)", "Official rule requires being above the 80th percentile in Class XII Board; 80% is used here as an indicative threshold—verify exact board cutoff on NSP.", "CSSS Guidelines p.1"),
            ],
            "source_documents": [
                _doc("doc_csss_g", "central-pm-usp-csss", "PM-USP CSSS Updated Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf", "central_csss_guidelines.pdf", "2024-02-07", "2022-23 onwards"),
                _doc("doc_csss_f", "central-pm-usp-csss", "PM-USP CSSS Official FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/FAQ_DOHE_CSSS.pdf", "central_csss_faq.pdf", "2024", "2022-23 onwards"),
            ],
            "limitations_or_notes": "Board-specific 80th percentile cutoffs vary by stream and state board each year; confirm your board cutoff list on NSP.",
        },
        # 2. NMMSS
        {
            "scheme_id": "central-nmmss",
            "scheme_name": "National Means-cum-Merit Scholarship Scheme (NMMSS)",
            "scheme_category": "School Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Department of School Education & Literacy, Ministry of Education",
            "short_purpose": "Supports meritorious Class IX–XII students from economically weaker sections to prevent school dropouts.",
            "overview": "Awards 1,00,000 fresh scholarships annually across India (5,471 quota for Rajasthan) to students selected through State-level Class VIII MAT/SAT tests studying in Government, Government-aided, or local body schools.",
            "benefits_summary": "Rs. 12,000 per annum (@ Rs. 1,000/month) from Class IX to Class XII via DBT.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/NMMSSGuidelines.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "2021-22 to 2025-26 (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Parental income <= Rs. 3,50,000 per annum",
                "Regular student in Class IX–XII at Govt / Govt-aided / local body school (not KVS/JNV/private)",
                "Selection via State-level Class VIII examination",
            ],
            "eligibility_summary": [
                "Parental income from all sources must not exceed Rs. 3,50,000 per annum.",
                "Must study as a regular student entering Class IX (continued up to Class XII) in a Government, Government-aided, or local body school.",
                "Students of Kendriya Vidyalayas, Jawahar Navodaya Vidyalayas, residential Govt schools, and private schools are not eligible.",
                "Continuation requires clear promotion and minimum 60% in Class X (55% for SC/ST).",
            ],
            "application_steps": [
                "Appear in and qualify the State/UT-level Class VIII NMMSS (MAT & SAT) selection test.",
                "Apply online on the National Scholarship Portal (scholarships.gov.in) after selection.",
                "Get verified by the School Principal and District/State Nodal Officer.",
            ],
            "documents_checklist": [
                _req_doc("Parental Income Certificate (<= Rs. 3.50 lakh/yr)", "officially_required", "Issued by competent authority", "NMMSS Guidelines p.1, 4"),
                _req_doc("Class VIII / previous class marksheet & NMMSS exam selection proof", "officially_required", "State MAT/SAT qualification", "NMMSS Guidelines p.4"),
                _req_doc("School bonafide enrollment certificate (Govt/aided/local body)", "officially_required", "Verified by school on NSP", "NMMSS Guidelines p.4"),
                _req_doc("SC/ST Caste Certificate", "conditional", "For 5% relaxation in Class X renewal criteria and reservation", "NMMSS Guidelines p.1, 4"),
            ],
            "eligibility_rules": [
                _rule("annual_family_income", "less_than_or_equal", 350000, "Parental income limit", "Parental income from all sources must not exceed Rs. 3,50,000 per annum.", "NMMSS Guidelines p.1, 4"),
                _rule("education_level", "in", ["Class 8", "Class 9-10", "Class 11-12"], "School stage (Class IX–XII / Class VIII exam)", "Awarded from Class IX to Class XII based on Class VIII state selection exam.", "NMMSS Guidelines p.1, 4"),
                _rule("education_status", "equals", "Enrolled / Studying", "Regular school enrollment", "Must be studying as a regular student in an eligible school.", "NMMSS Guidelines p.4"),
            ],
            "source_documents": [
                _doc("doc_nmmss_g", "central-nmmss", "NMMSS Revised Guidelines (March 2022)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/NMMSSGuidelines.pdf", "central_nmmss_guidelines.pdf", "2022-03", "2021-22 to 2025-26"),
            ],
            "limitations_or_notes": "School type (Govt/Govt-aided vs Private/KVS/JNV) and Class VIII selection exam qualification must be confirmed separately.",
        },
        # 3. AICTE Pragati Degree
        {
            "scheme_id": "central-aicte-pragati-degree",
            "scheme_name": "AICTE Pragati Scholarship Scheme for Girl Students (Technical Degree)",
            "scheme_category": "Technical Education Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "All India Council for Technical Education (AICTE)",
            "short_purpose": "Supports girl students pursuing AICTE-approved technical degree courses such as B.Tech/B.E./B.Pharm.",
            "overview": "AICTE scheme empowering young women in technical education by awarding 5,000 scholarships per year (plus all eligible applicants from 13 NER/UT regions) for 1st-year or 2nd-year lateral-entry technical degree students.",
            "benefits_summary": "Rs. 50,000 per annum lump sum for tuition, computer, books, stationery, and software (max 4 years; 3 years for lateral entry).",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2010_G.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Guidelines July 2020 (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Female candidates only (maximum two girl children per family)",
                "Admitted to 1st year or 2nd year (lateral entry) of AICTE-approved Degree course",
                "Annual family income <= Rs. 8,00,000",
            ],
            "eligibility_summary": [
                "Candidate must be a girl student admitted to 1st year (or 2nd year via lateral entry) of an AICTE-approved technical degree course.",
                "Maximum two girl children per family are eligible.",
                "Family income from all sources must not exceed Rs. 8 lakh per annum.",
                "Gap between qualifying exam and admission must not exceed 2 years; must not receive another scholarship.",
            ],
            "application_steps": [
                "Register via OTR and apply online on the National Scholarship Portal (scholarships.gov.in).",
                "Host AICTE institution verifies student admission and academic details online.",
                "State Department of Technical Education (DTE) completes second-level verification.",
            ],
            "documents_checklist": [
                _req_doc("State/UT Income Certificate (<= Rs. 8 lakh/yr)", "officially_required", "Issued by competent authority", "AICTE Pragati Degree Guidelines p.2"),
                _req_doc("Class 10+2 / qualifying exam marksheet", "officially_required", "Used for State/UT merit ranking", "AICTE Pragati Degree Guidelines p.3"),
                _req_doc("Admission letter / bonafide certificate from AICTE institution", "officially_required", "1st year or 2nd year lateral entry", "AICTE Pragati Degree Guidelines p.2-3"),
                _req_doc("Category certificate (SC/ST/OBC)", "conditional", "Required if claiming reserved category merit list", "AICTE Pragati Degree Guidelines p.4"),
            ],
            "eligibility_rules": [
                _rule("gender", "equals", "Female", "Female applicant", "Scheme is exclusively for girl students.", "AICTE Pragati Degree Guidelines p.2"),
                _rule("annual_family_income", "less_than_or_equal", 800000, "Family income limit", "Family income from all sources must not exceed Rs. 8,00,000 per annum.", "AICTE Pragati Degree Guidelines p.2"),
                _rule("education_level", "equals", "Undergraduate / Technical Degree", "AICTE Technical Degree", "Must be pursuing a technical degree course in an AICTE-approved institution.", "AICTE Pragati Degree Guidelines p.2"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be admitted and currently studying in the degree course.", "AICTE Pragati Degree Guidelines p.2"),
            ],
            "source_documents": [
                _doc("doc_prag_deg_g", "central-aicte-pragati-degree", "AICTE Pragati (Degree) Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2010_G.pdf", "central_aicte_pragati_degree.pdf", "2020-07", "2020-21 onwards"),
                _doc("doc_prag_deg_f", "central-aicte-pragati-degree", "AICTE Pragati (Degree) FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2010_F.pdf", "central_aicte_pragati_degree_faq.pdf", "2023", "Ongoing"),
            ],
            "limitations_or_notes": "Max 2 girl children per family and AICTE approval of institution are verified during institute/DTE scrutiny.",
        },
        # 4. AICTE Pragati Diploma
        {
            "scheme_id": "central-aicte-pragati-diploma",
            "scheme_name": "AICTE Pragati Scholarship Scheme for Girl Students (Technical Diploma)",
            "scheme_category": "Technical Education Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "All India Council for Technical Education (AICTE)",
            "short_purpose": "Supports girl students admitted to AICTE-approved technical diploma courses (Polytechnic).",
            "overview": "Awards 5,000 scholarships per year to female students entering 1st year or 2nd year (lateral entry) of AICTE-approved Diploma programmes based on Class 10 merit.",
            "benefits_summary": "Rs. 50,000 per annum lump sum for up to 3 years (2 years for lateral entry) via DBT.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2011_G.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Guidelines July 2020 (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Female candidates only (max 2 girls per family)",
                "AICTE-approved Technical Diploma (1st yr or 2nd yr lateral entry)",
                "Annual family income <= Rs. 8,00,000",
            ],
            "eligibility_summary": [
                "Girl student admitted to 1st year or 2nd year (lateral entry) of an AICTE-approved technical diploma course.",
                "Maximum two girl children per family.",
                "Family income <= Rs. 8 lakh per annum.",
                "Selection based on Class 10 / qualifying exam merit.",
            ],
            "application_steps": [
                "Apply online on National Scholarship Portal (scholarships.gov.in).",
                "Verification by host polytechnic/institute and State DTE.",
            ],
            "documents_checklist": [
                _req_doc("State/UT Income Certificate (<= Rs. 8 lakh/yr)", "officially_required", "", "AICTE Pragati Diploma Guidelines p.2"),
                _req_doc("Class 10th marksheet", "officially_required", "Used for State/UT merit selection", "AICTE Pragati Diploma Guidelines p.3"),
                _req_doc("AICTE institute admission proof", "officially_required", "", "AICTE Pragati Diploma Guidelines p.2"),
            ],
            "eligibility_rules": [
                _rule("gender", "equals", "Female", "Female applicant", "Exclusively for female candidates.", "AICTE Pragati Diploma Guidelines p.2"),
                _rule("annual_family_income", "less_than_or_equal", 800000, "Family income limit", "Family income from all sources must not exceed Rs. 8,00,000 per annum.", "AICTE Pragati Diploma Guidelines p.2"),
                _rule("education_level", "equals", "Diploma / ITI", "Technical Diploma course", "Must be pursuing a technical diploma in an AICTE-approved institution.", "AICTE Pragati Diploma Guidelines p.2"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be currently enrolled in the diploma course.", "AICTE Pragati Diploma Guidelines p.2"),
            ],
            "source_documents": [
                _doc("doc_prag_dip_g", "central-aicte-pragati-diploma", "AICTE Pragati (Diploma) Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2011_G.pdf", "central_aicte_pragati_diploma.pdf", "2020-07", "2020-21 onwards"),
                _doc("doc_prag_dip_f", "central-aicte-pragati-diploma", "AICTE Pragati (Diploma) FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2011_F.pdf", "central_aicte_pragati_diploma_faq.pdf", "2023", "Ongoing"),
            ],
            "limitations_or_notes": "Max 2 girls per family and 2-year max gap since Class 10 are checked during verification.",
        },
        # 5. AICTE Saksham Degree
        {
            "scheme_id": "central-aicte-saksham-degree",
            "scheme_name": "AICTE Saksham Scholarship Scheme for Specially Abled Students (Degree)",
            "scheme_category": "Disability & Technical Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "All India Council for Technical Education (AICTE)",
            "short_purpose": "Supports specially-abled students (>=40% disability) pursuing AICTE-approved technical degree courses.",
            "overview": "All eligible specially-abled students with >=40% disability admitted to 1st year or 2nd year (lateral entry) of AICTE-approved technical degree courses receive scholarship support without fixed slot caps.",
            "benefits_summary": "Rs. 50,000 per annum lump sum for up to 4 years (3 years for lateral entry) via DBT.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2012_G.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Guidelines July 2020 (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Benchmark disability >= 40%",
                "AICTE-approved Technical Degree (1st yr or 2nd yr lateral entry)",
                "Annual family income <= Rs. 8,00,000",
            ],
            "eligibility_summary": [
                "Specially-abled student having disability of not less than 40%.",
                "Admitted to 1st year or 2nd year (lateral entry) of an AICTE-approved Degree course.",
                "Family income from all sources <= Rs. 8 lakh per annum.",
            ],
            "application_steps": [
                "Apply online on National Scholarship Portal (scholarships.gov.in).",
                "Verified by host AICTE institution and State DTE.",
            ],
            "documents_checklist": [
                _req_doc("Valid Disability Certificate (>=40%)", "officially_required", "Issued by competent medical authority", "AICTE Saksham Degree Guidelines p.2"),
                _req_doc("State/UT Income Certificate (<= Rs. 8 lakh/yr)", "officially_required", "", "AICTE Saksham Degree Guidelines p.2"),
                _req_doc("Institute admission / bonafide proof", "officially_required", "", "AICTE Saksham Degree Guidelines p.2"),
            ],
            "eligibility_rules": [
                _rule("has_disability", "equals", True, "Specially-abled status", "Applicant must be a specially-abled student.", "AICTE Saksham Degree Guidelines p.2"),
                _rule("disability_percentage", "greater_than_or_equal", 40, "Minimum 40% disability", "Disability must be not less than 40%.", "AICTE Saksham Degree Guidelines p.2"),
                _rule("annual_family_income", "less_than_or_equal", 800000, "Family income limit", "Family income from all sources must not exceed Rs. 8,00,000 per annum.", "AICTE Saksham Degree Guidelines p.2"),
                _rule("education_level", "equals", "Undergraduate / Technical Degree", "AICTE Technical Degree", "Admitted to an AICTE-approved Technical Degree programme.", "AICTE Saksham Degree Guidelines p.2"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be enrolled and studying in the course.", "AICTE Saksham Degree Guidelines p.2"),
            ],
            "source_documents": [
                _doc("doc_sak_deg_g", "central-aicte-saksham-degree", "AICTE Saksham (Degree) Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2012_G.pdf", "central_aicte_saksham_degree.pdf", "2020-07", "2020-21 onwards"),
                _doc("doc_sak_deg_f", "central-aicte-saksham-degree", "AICTE Saksham (Degree) FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2012_F.pdf", "central_aicte_saksham_degree_faq.pdf", "2023", "Ongoing"),
            ],
            "limitations_or_notes": "Max 2-year gap between qualifying exam and admission applies.",
        },
        # 6. AICTE Saksham Diploma
        {
            "scheme_id": "central-aicte-saksham-diploma",
            "scheme_name": "AICTE Saksham Scholarship Scheme for Specially Abled Students (Diploma)",
            "scheme_category": "Disability & Technical Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "All India Council for Technical Education (AICTE)",
            "short_purpose": "Supports specially-abled students (>=40% disability) pursuing AICTE-approved technical diploma courses.",
            "overview": "All eligible specially-abled students with >=40% disability admitted to 1st year or 2nd year (lateral entry) of AICTE-approved Diploma courses receive annual financial support.",
            "benefits_summary": "Rs. 50,000 per annum lump sum for up to 3 years (2 years for lateral entry) via DBT.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2013_G.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Guidelines July 2020 (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Benchmark disability >= 40%",
                "AICTE-approved Technical Diploma",
                "Annual family income <= Rs. 8,00,000",
            ],
            "eligibility_summary": [
                "Specially-abled student with >= 40% disability.",
                "Admitted to 1st year or 2nd year (lateral entry) of an AICTE-approved Diploma course.",
                "Annual family income <= Rs. 8 lakh.",
            ],
            "application_steps": [
                "Submit online application on National Scholarship Portal (scholarships.gov.in).",
                "Verified by host polytechnic/institute and State DTE.",
            ],
            "documents_checklist": [
                _req_doc("Valid Disability Certificate (>=40%)", "officially_required", "", "AICTE Saksham Diploma Guidelines p.2"),
                _req_doc("State/UT Income Certificate (<= Rs. 8 lakh/yr)", "officially_required", "", "AICTE Saksham Diploma Guidelines p.2"),
                _req_doc("Institute admission proof", "officially_required", "", "AICTE Saksham Diploma Guidelines p.2"),
            ],
            "eligibility_rules": [
                _rule("has_disability", "equals", True, "Specially-abled status", "Applicant must be a specially-abled student.", "AICTE Saksham Diploma Guidelines p.2"),
                _rule("disability_percentage", "greater_than_or_equal", 40, "Minimum 40% disability", "Disability must be not less than 40%.", "AICTE Saksham Diploma Guidelines p.2"),
                _rule("annual_family_income", "less_than_or_equal", 800000, "Family income limit", "Family income must not exceed Rs. 8,00,000 per annum.", "AICTE Saksham Diploma Guidelines p.2"),
                _rule("education_level", "equals", "Diploma / ITI", "Technical Diploma course", "Admitted to an AICTE-approved Technical Diploma programme.", "AICTE Saksham Diploma Guidelines p.2"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be enrolled and studying in the diploma course.", "AICTE Saksham Diploma Guidelines p.2"),
            ],
            "source_documents": [
                _doc("doc_sak_dip_g", "central-aicte-saksham-diploma", "AICTE Saksham (Diploma) Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2013_G.pdf", "central_aicte_saksham_diploma.pdf", "2020-07", "2020-21 onwards"),
                _doc("doc_sak_dip_f", "central-aicte-saksham-diploma", "AICTE Saksham (Diploma) FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2013_F.pdf", "central_aicte_saksham_diploma_faq.pdf", "2023", "Ongoing"),
            ],
            "limitations_or_notes": "Max 2-year gap between qualifying exam and admission applies.",
        },
        # 7. AICTE Swanath Degree
        {
            "scheme_id": "central-aicte-swanath-degree",
            "scheme_name": "AICTE Swanath Scholarship Scheme (Technical Degree)",
            "scheme_category": "Student Welfare & Technical Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "All India Council for Technical Education (AICTE)",
            "short_purpose": "Supports orphans, Covid-19 bereaved students, wards of martyred armed/CAPF personnel, or children of critically ill/disabled parents in AICTE degree courses.",
            "overview": "Updated May 2025 guidelines award 1,000 scholarships for Degree students (out of 2,000 total) studying in regular mode in AICTE-approved institutions.",
            "benefits_summary": "Rs. 50,000 per annum for every year of study (up to 4 years for degree).",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3039_G.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "May 2025 Guidelines (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Orphan / parent died due to Covid-19 / ward of Shaheed Armed/CAPF / parent >80% disabled or critically ill",
                "Family income <= Rs. 8,00,000 per annum",
                "Currently studying in AICTE-approved Degree course (regular mode)",
            ],
            "eligibility_summary": [
                "Candidate belongs to: (i) Orphan, OR (ii) Parent(s) died due to Covid-19, OR (iii) Ward of martyred Armed Forces/CAPF personnel, OR (iv) Parent suffering from critical life-threatening disease or >80% accidental disability.",
                "Annual family income <= Rs. 8,00,000.",
                "Currently studying in 1st/2nd/3rd/4th year of regular AICTE-approved Degree course.",
                "Must not be receiving any other Central/State/AICTE scholarship.",
            ],
            "application_steps": [
                "Apply online on National Scholarship Portal (scholarships.gov.in).",
                "Upload supporting death/martyr/medical/orphan certificates and income certificate.",
                "Verify through Institute Nodal Officer and State DTE.",
            ],
            "documents_checklist": [
                _req_doc("State/UT Income Certificate (<= Rs. 8 lakh/yr)", "officially_required", "", "AICTE Swanath Guidelines May 2025 p.2"),
                _req_doc("Orphan / Parent Death / Shaheed / Medical Disability Certificate", "officially_required", "According to qualifying sub-category", "AICTE Swanath Guidelines May 2025 p.2"),
                _req_doc("10+2 & 10th Marksheets + AICTE Institute Bonafide", "officially_required", "Used for merit and tie-breaking", "AICTE Swanath Guidelines May 2025 p.4"),
            ],
            "eligibility_rules": [
                _rule("is_orphan_or_single_parent_child", "equals", True, "Orphan / bereaved / vulnerable guardian category", "Must be an orphan, Covid-19 bereaved student, ward of martyred forces, or child of critically ill/>80% disabled parent.", "AICTE Swanath Guidelines p.2"),
                _rule("annual_family_income", "less_than_or_equal", 800000, "Family income limit", "Family income must not exceed Rs. 8,00,000 per annum.", "AICTE Swanath Guidelines p.2"),
                _rule("education_level", "equals", "Undergraduate / Technical Degree", "AICTE Degree course", "Studying in regular mode in an AICTE-approved Degree programme.", "AICTE Swanath Guidelines p.2"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Currently studying in 1st–4th year.", "AICTE Swanath Guidelines p.2"),
            ],
            "source_documents": [
                _doc("doc_swan_deg_g", "central-aicte-swanath-degree", "AICTE Swanath Scholarship Guidelines (May 2025)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3039_G.pdf", "central_aicte_swanath_degree.pdf", "2025-05", "2025-26 onwards"),
                _doc("doc_swan_deg_f", "central-aicte-swanath-degree", "AICTE Swanath (Degree) FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3039_F.pdf", "central_aicte_swanath_degree_faq.pdf", "2025", "Ongoing"),
            ],
            "limitations_or_notes": "Profile field captures orphan/single-parent/bereaved status broadly; confirm specific sub-category documentation (e.g., Covid-19/Shaheed/medical certificate) before applying.",
        },
        # 8. AICTE Swanath Diploma
        {
            "scheme_id": "central-aicte-swanath-diploma",
            "scheme_name": "AICTE Swanath Scholarship Scheme (Technical Diploma)",
            "scheme_category": "Student Welfare & Technical Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "All India Council for Technical Education (AICTE)",
            "short_purpose": "Supports orphans and bereaved/vulnerable students pursuing regular AICTE-approved Technical Diploma courses.",
            "overview": "Allocates 1,000 scholarships per year for Diploma students under the May 2025 AICTE Swanath guidelines based on Class 10 merit.",
            "benefits_summary": "Rs. 50,000 per annum for every year of study (up to 3 years for diploma).",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3038_G.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "May 2025 Guidelines (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Orphan / Covid-19 bereaved / Shaheed ward / critically ill parent",
                "Family income <= Rs. 8,00,000 per annum",
                "Currently studying in AICTE-approved Diploma course (regular mode)",
            ],
            "eligibility_summary": [
                "Same orphan/bereaved/vulnerable parent eligibility as Swanath Degree.",
                "Annual family income <= Rs. 8,00,000.",
                "Currently studying in 1st/2nd/3rd year of regular AICTE-approved Diploma course.",
            ],
            "application_steps": [
                "Apply online on National Scholarship Portal (scholarships.gov.in).",
                "Verify through host diploma institute and State DTE.",
            ],
            "documents_checklist": [
                _req_doc("State/UT Income Certificate (<= Rs. 8 lakh/yr)", "officially_required", "", "AICTE Swanath Guidelines May 2025 p.2"),
                _req_doc("Orphan / Parent Death / Shaheed / Medical Disability Certificate", "officially_required", "", "AICTE Swanath Guidelines May 2025 p.2"),
                _req_doc("Class 10th marksheet & Diploma enrollment proof", "officially_required", "", "AICTE Swanath Guidelines May 2025 p.4"),
            ],
            "eligibility_rules": [
                _rule("is_orphan_or_single_parent_child", "equals", True, "Orphan / bereaved / vulnerable guardian category", "Must satisfy one of the four Swanath vulnerability categories.", "AICTE Swanath Guidelines p.2"),
                _rule("annual_family_income", "less_than_or_equal", 800000, "Family income limit", "Family income must not exceed Rs. 8,00,000 per annum.", "AICTE Swanath Guidelines p.2"),
                _rule("education_level", "equals", "Diploma / ITI", "AICTE Diploma course", "Studying in regular mode in an AICTE-approved Diploma programme.", "AICTE Swanath Guidelines p.2"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Currently studying in 1st–3rd year.", "AICTE Swanath Guidelines p.2"),
            ],
            "source_documents": [
                _doc("doc_swan_dip_g", "central-aicte-swanath-diploma", "AICTE Swanath Scholarship Guidelines (May 2025)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3038_G.pdf", "central_aicte_swanath_diploma.pdf", "2025-05", "2025-26 onwards"),
                _doc("doc_swan_dip_f", "central-aicte-swanath-diploma", "AICTE Swanath (Diploma) FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3038_F.pdf", "central_aicte_swanath_diploma_faq.pdf", "2025", "Ongoing"),
            ],
            "limitations_or_notes": "Confirm exact sub-category proof requirements on NSP.",
        },
        # 9. UGC National Scholarship for PG Studies
        {
            "scheme_id": "central-ugc-pg-scholarship",
            "scheme_name": "National Scholarship for Post Graduate Studies (UGC)",
            "scheme_category": "Postgraduate Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "University Grants Commission (UGC)",
            "short_purpose": "Supports full-time first-time Postgraduate degree students under 30 years of age across UGC-recognized universities/colleges.",
            "overview": "Provides 10,000 national scholarships annually (30% reserved for women, with priority for single/twin/fraternal girl children) for pursuing a first regular full-time Postgraduate degree in India.",
            "benefits_summary": "Rs. 15,000 per month for 10 months per year for 2 years (via DBT).",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/Guidelines_NATIONAL_SCHOLARSHIP_FOR_POSTGRADUATE_STUDIES_UGC_2324.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "2023-24 guidelines (NSP 2026-27 cycle open 16-09-2026 to 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 16-09-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Below 30 years of age at admission in 1st semester/year of PG",
                "Regular/full-time first PG degree in UGC-recognized/NAAC-accredited/INI institution",
                "Distance/correspondence/part-time PG modes are not eligible",
            ],
            "eligibility_summary": [
                "Admitted to the 1st year of a first regular/full-time Postgraduate degree programme.",
                "Must be below 30 years of age as on the date of admission to the PG programme.",
                "University/college must be UGC-recognized (Section 2(f)/3 with valid NAAC, Govt-funded, or INI) with a valid AISHE code.",
                "Must not receive any other scholarship/fellowship simultaneously.",
            ],
            "application_steps": [
                "Register on NSP with OTR and apply under UGC National Scholarship for Post Graduate Studies.",
                "Institution verifies AISHE code, UG degree marks, and full-time PG admission.",
            ],
            "documents_checklist": [
                _req_doc("Undergraduate Degree Marksheet / Certificate", "officially_required", "Used for merit ranking", "UGC PG Guidelines p.2, 4"),
                _req_doc("First-year regular PG admission proof", "officially_required", "Verified by Institution Nodal Officer", "UGC PG Guidelines p.2-3"),
                _req_doc("Age proof (Class 10 certificate / DOB)", "officially_required", "Must be < 30 years at admission", "UGC PG Guidelines p.2"),
                _req_doc("Single/Twin/Fraternal Girl Child Affidavit", "conditional", "Only if applying under Single Girl Child priority", "UGC PG Guidelines p.2"),
            ],
            "eligibility_rules": [
                _rule("age", "less_than", 30, "Age below 30 years", "Applicant must be below 30 years of age on the date of PG admission.", "UGC PG Guidelines p.2"),
                _rule("education_level", "equals", "Postgraduate", "Postgraduate degree", "Must be pursuing a first full-time Postgraduate degree programme.", "UGC PG Guidelines p.2-3"),
                _rule("education_status", "equals", "Enrolled / Studying", "Full-time enrollment", "Must be admitted in regular/full-time mode.", "UGC PG Guidelines p.2-3"),
            ],
            "source_documents": [
                _doc("doc_ugc_pg_g", "central-ugc-pg-scholarship", "UGC National Scholarship for PG Studies Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/Guidelines_NATIONAL_SCHOLARSHIP_FOR_POSTGRADUATE_STUDIES_UGC_2324.pdf", "central_ugc_pg_guidelines.pdf", "2023-24", "2023-24 onwards"),
                _doc("doc_ugc_pg_f", "central-ugc-pg-scholarship", "UGC PG Scholarship FAQs", "FAQ", "https://scholarships.gov.in/public/FAQ/FAQ_NSPG.pdf", "central_ugc_pg_faq.pdf", "2023", "Ongoing"),
            ],
            "limitations_or_notes": "Only first PG degree in regular mode at NAAC-accredited/Govt/INI institutions qualifies.",
        },
        # 10. Top Class SC
        {
            "scheme_id": "central-top-class-sc",
            "scheme_name": "Central Sector Scholarship of Top Class Education for SC Students",
            "scheme_category": "Category-Specific Higher Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Department of Social Justice & Empowerment, Ministry of Social Justice & Empowerment",
            "short_purpose": "Full tuition fee and academic allowance support for meritorious SC students admitted to notified premier institutions.",
            "overview": "Applicable from 2025-26, supports SC students who secure admission in notified Top Class institutions (IITs, IIMs, AIIMS, NITs, NLUs, NAAC A++/A+, Top 100 NIRF).",
            "benefits_summary": "Full tuition fee & non-refundable charges (capped at Rs. 2.00 lakh/year for private institutes) + Rs. 86,000 academic allowance in 1st year and Rs. 41,000/year thereafter.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/Top_Class_Education_Scheme_2018.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Applicable from 2025-26 (NSP 2026-27 fresh application closed 11-12-2026; verification open Jan 2027)",
            "deadlines_text": "NSP 2026-27 student application closed on 11-12-2026; institute/DNO verification open till Jan 2027.",
            "key_conditions_summary": [
                "Scheduled Caste (SC) students only",
                "Total annual family income <= Rs. 8,00,000",
                "Admitted to notified Top Class institution beyond Class 12 (max 2 siblings per family)",
            ],
            "eligibility_summary": [
                "Student belongs to Scheduled Caste (SC) category.",
                "Total annual family income from all sources up to Rs. 8.00 lakh.",
                "Secured admission in a full-time prescribed course beyond Class 12 in a Ministry-notified Top Class institution.",
                "Maximum 2 siblings per family can avail the scheme.",
            ],
            "application_steps": [
                "Apply online via NSP (scholarships.gov.in) after securing admission in a notified Top Class institute.",
                "Institute verifies caste, income certificate, merit rank, and fee structure.",
            ],
            "documents_checklist": [
                _req_doc("SC Caste Certificate", "officially_required", "", "Top Class SC Guidelines p.1-2"),
                _req_doc("Income Certificate (<= Rs. 8 lakh/yr)", "officially_required", "Issued by Tehsildar/Revenue officer (or employer + consolidated)", "Top Class SC Guidelines p.1"),
                _req_doc("Notified institute admission letter & fee receipt", "officially_required", "", "Top Class SC Guidelines p.1, 3"),
                _req_doc("Sibling count affidavit (max 2 siblings)", "officially_required", "Affidavit certifying not 3rd sibling", "Top Class SC Guidelines p.2"),
            ],
            "eligibility_rules": [
                _rule("social_category", "equals", "SC", "SC category", "Applicant must belong to the Scheduled Caste (SC) category.", "Top Class SC Guidelines p.1"),
                _rule("annual_family_income", "less_than_or_equal", 800000, "Family income limit", "Total annual family income from all sources must be up to Rs. 8,00,000.", "Top Class SC Guidelines p.1"),
                _rule("education_level", "in", ["Undergraduate / Technical Degree", "Postgraduate"], "Higher education beyond Class 12", "Covers full-time courses beyond Class 12 in notified institutions.", "Top Class SC Guidelines p.1"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active admission", "Must have secured admission in a full-time course.", "Top Class SC Guidelines p.1"),
            ],
            "source_documents": [
                _doc("doc_tc_sc_g", "central-top-class-sc", "Top Class Scholarship for SC Students Guidelines (2025-26)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/Top_Class_Education_Scheme_2018.pdf", "central_top_class_sc_guidelines.pdf", "2025-26", "2025-26 onwards"),
                _doc("doc_tc_sc_f", "central-top-class-sc", "Top Class SC FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/Top_Class_Education_Scheme_2018_FAQ.pdf", "central_top_class_sc_faq.pdf", "2024", "Ongoing"),
            ],
            "limitations_or_notes": "Admission must be in a Ministry-notified Top Class institution within its allocated slots.",
        },
        # 11. PM-YASASVI School OBC/EBC/DNT
        {
            "scheme_id": "central-pm-yasasvi-school-obc",
            "scheme_name": "PM-YASASVI Top Class Education in Schools for OBC, EBC and DNT Students",
            "scheme_category": "School Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Department of Social Justice & Empowerment",
            "short_purpose": "Funds tuition, hostel, and school charges for meritorious OBC, EBC, and DNT students in Class 9–12 at shortlisted Top Class Schools.",
            "overview": "Central Sector component under PM-YASASVI providing premium school education grants (30% reserved for girls) for OBC, EBC, and DNT students in shortlisted Top Class Schools.",
            "benefits_summary": "Up to Rs. 75,000/annum for Class 9–10 and up to Rs. 1,25,000/annum for Class 11–12 covering tuition, hostel, and school charges.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/3061_G.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "NSP 2026-27 cycle open 22-10-2026 to 31-12-2026",
            "deadlines_text": "NSP 2026-27 student application open 22-10-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "OBC, EBC, or DNT category",
                "Annual household income < Rs. 2,50,000",
                "Studying in Class 9–12 at a shortlisted Top Class School",
            ],
            "eligibility_summary": [
                "Belongs to OBC, EBC, or DNT category.",
                "Household annual income less than Rs. 2.5 lakh.",
                "Studying in Class 9 to 12 in a shortlisted Top Class School (100% pass record).",
            ],
            "application_steps": [
                "Apply online on NSP (scholarships.gov.in) with previous class marks.",
                "Verified online by School Nodal Officer and confirmed by State Government.",
            ],
            "documents_checklist": [
                _req_doc("OBC / EBC / DNT Certificate", "officially_required", "", "PM-YASASVI School Guidelines p.1"),
                _req_doc("Household Income Certificate (< Rs. 2.5 lakh/yr)", "officially_required", "", "PM-YASASVI School Guidelines p.1"),
                _req_doc("Previous class marksheet & Top Class School enrollment", "officially_required", "", "PM-YASASVI School Guidelines p.1"),
            ],
            "eligibility_rules": [
                _rule("social_category", "in", ["OBC", "EBC", "DNT", "MBC"], "OBC/EBC/DNT category", "Must belong to OBC, EBC, or DNT categories.", "PM-YASASVI School Guidelines p.1"),
                _rule("annual_family_income", "less_than", 250000, "Household income limit", "Household annual income must be less than Rs. 2,50,000.", "PM-YASASVI School Guidelines p.1"),
                _rule("education_level", "in", ["Class 9-10", "Class 11-12"], "Class 9–12 school level", "Covers education from Class 9 through Class 12.", "PM-YASASVI School Guidelines p.1"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active school enrollment", "Must be studying in a shortlisted Top Class School.", "PM-YASASVI School Guidelines p.1"),
            ],
            "source_documents": [
                _doc("doc_yas_sch", "central-pm-yasasvi-school-obc", "PM-YASASVI Top Class School Education Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/3061_G.pdf", "central_pm_yasasvi_school_obc.pdf", "2022", "Ongoing"),
            ],
            "limitations_or_notes": "School must be on the Ministry's shortlisted Top Class Schools list.",
        },
        # 12. PM-YASASVI College OBC/EBC/DNT
        {
            "scheme_id": "central-pm-yasasvi-college-obc",
            "scheme_name": "PM-YASASVI Top Class Education in College for OBC, EBC and DNT Students",
            "scheme_category": "Category-Specific Higher Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Department of Social Justice & Empowerment",
            "short_purpose": "Comprehensive tuition, living allowance, books, and laptop grant for OBC/EBC/DNT students in notified Top Class colleges.",
            "overview": "As amended from 2023-24, supports OBC, EBC, and DNT students pursuing full-time courses beyond Class XII in notified Top Class institutions (IITs/IIMs/AIIMS/NITs/NLUs/NAAC A+/NIRF Top 100).",
            "benefits_summary": "Full tuition (up to Rs. 2.00 lakh/yr private; Rs. 3.72 lakh/yr CPL) + Rs. 3,000/month living expenses + Rs. 5,000/year books + Rs. 45,000 one-time computer/laptop.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/ApprovedmodifieddraftofTopClassCollege.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Amended 2023-24 onwards (NSP 2026-27 cycle closed 11-12-2026; verification open Jan 2027)",
            "deadlines_text": "NSP 2026-27 student application closed 11-12-2026; verification open till Jan 2027.",
            "key_conditions_summary": [
                "OBC, EBC, or DNT category",
                "Annual family income <= Rs. 2,50,000",
                "Full-time course beyond Class XII in notified Top Class institution (max 2 siblings)",
            ],
            "eligibility_summary": [
                "Student belongs to OBC, EBC, or DNT category.",
                "Total annual family income from all sources up to Rs. 2.50 lakh.",
                "Admitted to a full-time prescribed course beyond Class XII in a Ministry-notified Top Class college/university.",
                "Maximum 2 siblings in a family may avail the scheme.",
            ],
            "application_steps": [
                "Apply on NSP (scholarships.gov.in) after taking admission in a notified Top Class institute.",
                "Institute verifies caste, income, merit rank, and fees before forwarding to Ministry.",
            ],
            "documents_checklist": [
                _req_doc("OBC / EBC / DNT Certificate", "officially_required", "", "PM-YASASVI College Guidelines p.1, 4"),
                _req_doc("Annual Family Income Certificate (<= Rs. 2.50 lakh)", "officially_required", "", "PM-YASASVI College Guidelines p.1, 4"),
                _req_doc("Admission proof in notified Top Class institute & fee details", "officially_required", "", "PM-YASASVI College Guidelines p.1, 4"),
                _req_doc("Affidavit certifying <= 2 siblings availing scheme", "officially_required", "", "PM-YASASVI College Guidelines p.2"),
            ],
            "eligibility_rules": [
                _rule("social_category", "in", ["OBC", "EBC", "DNT", "MBC"], "OBC/EBC/DNT category", "Must belong to OBC, EBC, or DNT categories.", "PM-YASASVI College Guidelines p.1"),
                _rule("annual_family_income", "less_than_or_equal", 250000, "Family income limit", "Annual family income must be up to Rs. 2,50,000.", "PM-YASASVI College Guidelines p.1"),
                _rule("education_level", "in", ["Undergraduate / Technical Degree", "Postgraduate", "Diploma / ITI"], "Post-Class XII full-time study", "Must be pursuing a full-time course beyond Class XII.", "PM-YASASVI College Guidelines p.1"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must have secured admission and started attending classes.", "PM-YASASVI College Guidelines p.3"),
            ],
            "source_documents": [
                _doc("doc_yas_col", "central-pm-yasasvi-college-obc", "PM-YASASVI Top Class College Guidelines (Amended 2023-24)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/ApprovedmodifieddraftofTopClassCollege.pdf", "central_pm_yasasvi_college_obc.pdf", "2023-24", "2023-24 onwards"),
            ],
            "limitations_or_notes": "Only notified Top Class institutions within allocated slots are covered.",
        },
        # 13. Free Coaching for SCs, OBCs and PM CARES
        {
            "scheme_id": "central-free-coaching-sc-obc-pmcares",
            "scheme_name": "Scheme of Free Coaching for SCs, OBCs and Beneficiaries of PM CARES Children Scheme",
            "scheme_category": "Competitive Exam Coaching",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Department of Social Justice & Empowerment (via Dr. Ambedkar Foundation)",
            "short_purpose": "Provides free competitive exam coaching (UPSC, State PSC, Banking, JEE, NEET, CAT, CLAT, GRE) through empanelled Central Universities (DACE).",
            "overview": "Applicable from 2024-25, selects 3,500 students annually for free quality coaching at Dr. Ambedkar Centres of Excellence (DACE) in Central Universities.",
            "benefits_summary": "Free coaching for competitive/entrance exams; verify stipend details in complete guidelines.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/guid_3108.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Applicable 2024-25 onwards (NSP 2026-27 open 03-08-2026 to 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 03-08-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "SC or OBC with family income <= Rs. 8,00,000/yr, OR PM CARES Children Scheme beneficiary",
                "Minimum 50% marks in qualifying exam (Class X for UG-entrance; Class XII for PG/graduate-level exams)",
                "Availed maximum twice in lifetime",
            ],
            "eligibility_summary": [
                "SC or OBC students with total family income <= Rs. 8.00 lakh per annum, OR PM CARES Children Scheme beneficiaries (no income cap).",
                "Minimum 50% marks in Class X (for Class XII-level entrance exams) or Class XII (for graduate-level exams).",
                "Cannot avail the scheme more than twice.",
            ],
            "application_steps": [
                "Apply online via NSP / DAF portal as notified.",
                "Upload caste/PM CARES certificate, revenue-officer income certificate, and marksheets.",
            ],
            "documents_checklist": [
                _req_doc("SC/OBC Caste Certificate OR PM CARES Beneficiary ID Certificate", "officially_required", "", "Free Coaching Guidelines 2024-25 p.2"),
                _req_doc("Revenue Officer Income Certificate (<= Rs. 8 lakh/yr)", "conditional", "Required for SC/OBC; waived for PM CARES beneficiaries", "Free Coaching Guidelines 2024-25 p.2"),
                _req_doc("Class X / XII Marksheet (>=50% marks)", "officially_required", "", "Free Coaching Guidelines 2024-25 p.3"),
            ],
            "eligibility_rules": [
                _group(
                    "ANY",
                    [
                        _group(
                            "ALL",
                            [
                                _rule("social_category", "in", ["SC", "OBC"], "SC or OBC category", "Must belong to SC or OBC.", "Free Coaching Guidelines p.2"),
                                _rule("annual_family_income", "less_than_or_equal", 800000, "Income <= Rs. 8 lakh", "Family income <= Rs. 8.00 lakh/yr for SC/OBC.", "Free Coaching Guidelines p.2"),
                            ],
                            "SC/OBC with income limit",
                            "SC or OBC applicants with family income <= Rs. 8 lakh/year.",
                            "Free Coaching Guidelines p.2",
                        ),
                        _rule("is_orphan_or_single_parent_child", "equals", True, "PM CARES / Orphan beneficiary check", "PM CARES Children Scheme beneficiaries are eligible without income cap (verify PM CARES Beneficiary ID).", "Free Coaching Guidelines p.2"),
                    ],
                    "Target beneficiary group (SC/OBC income-eligible OR PM CARES beneficiary)",
                    "Eligible if SC/OBC with income <= Rs. 8 lakh OR PM CARES Children beneficiary.",
                    "Free Coaching Guidelines p.2",
                ),
                _rule("previous_exam_percentage", "greater_than_or_equal", 50, "Minimum 50% qualifying marks", "Students with less than 50% marks in Class X/XII are not considered.", "Free Coaching Guidelines p.3"),
                _rule("education_status", "in", ["Preparing for Competitive Exams", "Enrolled / Studying", "Completed"], "Exam preparation eligibility", "Must be studying in/passed Class XII or final-year/completed UG depending on target exam.", "Free Coaching Guidelines p.3"),
            ],
            "source_documents": [
                _doc("doc_fc_g", "central-free-coaching-sc-obc-pmcares", "Free Coaching for SCs, OBCs & PM CARES Guidelines (2024-25)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/guid_3108.pdf", "central_free_coaching_sc_obc_pmcares.pdf", "2024-25", "2024-25 onwards"),
                _doc("doc_fc_f", "central-free-coaching-sc-obc-pmcares", "Free Coaching Scheme FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/faq_3108.pdf", "central_free_coaching_sc_obc_pmcares_faq.pdf", "2024", "Ongoing"),
            ],
            "limitations_or_notes": "If qualifying via the orphan/PM CARES branch, you must hold an official Central Government PM CARES Children Scheme Beneficiary ID.",
        },
        # 14. Tribal Top Class ST
        {
            "scheme_id": "central-tribal-top-class-st",
            "scheme_name": "National Fellowship and Scholarship for Higher Education of ST Students (Top Class Scholarship)",
            "scheme_category": "Category-Specific Higher Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Ministry of Tribal Affairs",
            "short_purpose": "100% tuition, stipend, books, and one-time computer grant for ST students in 252 notified premier institutions.",
            "overview": "Central Sector Scheme (Part-B Scholarship) funding ST students admitted to Ministry-notified premier Graduate and Postgraduate institutes across Engineering, Medicine, Management, Law, and Sciences.",
            "benefits_summary": "Full Govt tuition/fees (up to Rs. 2.50 lakh/yr private) + Rs. 3,000/month stipend + Rs. 5,000/yr books + Rs. 45,000 one-time computer/accessories.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/tribalfellowshipguideline.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "2021-22 to 2025-26 (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Scheduled Tribe (ST) students only",
                "Total family income <= Rs. 6,00,000 per annum",
                "Admitted to a Ministry-notified Top Class institute (Graduate or PG)",
            ],
            "eligibility_summary": [
                "Scheduled Tribe (ST) students who have secured admission in Ministry-notified institutes/courses.",
                "Total parental/family income from all sources must not exceed Rs. 6.0 lakh per annum (waived for orphans supported by guardian).",
                "Cannot claim another Centre/State scholarship for the same study.",
            ],
            "application_steps": [
                "Apply online on National Scholarship Portal (scholarships.gov.in).",
                "Verify admission, ST certificate, and income certificate through Institute Nodal Officer and Ministry.",
            ],
            "documents_checklist": [
                _req_doc("ST Caste Certificate", "officially_required", "", "MoTA Top Class Guidelines p.17, 20"),
                _req_doc("Family Income Certificate (<= Rs. 6 lakh/yr)", "conditional", "Not applicable to orphans supported by guardian", "MoTA Top Class Guidelines p.17-18"),
                _req_doc("Notified institution admission & fee receipt", "officially_required", "", "MoTA Top Class Guidelines p.19-20"),
            ],
            "eligibility_rules": [
                _rule("social_category", "equals", "ST", "ST category", "Applicant must belong to a Scheduled Tribe (ST).", "MoTA Top Class Guidelines p.17"),
                _rule("annual_family_income", "less_than_or_equal", 600000, "Family income limit", "Total family income from all sources must not exceed Rs. 6,00,000 per annum.", "MoTA Top Class Guidelines p.17"),
                _rule("education_level", "in", ["Undergraduate / Technical Degree", "Postgraduate"], "Graduate / PG in notified institute", "Covers Graduate and Postgraduate courses in notified Top Class institutes.", "MoTA Top Class Guidelines p.17"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must have secured admission in the notified course.", "MoTA Top Class Guidelines p.17"),
            ],
            "source_documents": [
                _doc("doc_st_tc_g", "central-tribal-top-class-st", "MoTA National Fellowship & Scholarship for ST Guidelines", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/tribalfellowshipguideline.pdf", "central_tribal_topclass_st.pdf", "2021-22", "2021-22 to 2025-26"),
                _doc("doc_st_tc_f", "central-tribal-top-class-st", "MoTA ST Top Class FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/tribalfellowshipfaq.pdf", "central_tribal_topclass_st_faq.pdf", "2023", "Ongoing"),
            ],
            "limitations_or_notes": "Valid only for the 252 Ministry-notified premier institutes; other ST college students apply under Post-Matric ST Scholarship.",
        },
        # 15. DEPwD Post-Matric Scholarship
        {
            "scheme_id": "central-depd-pwd-postmatric",
            "scheme_name": "Post-Matric Scholarship for Students with Disabilities (DEPwD)",
            "scheme_category": "Disability & Higher Education",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Department of Empowerment of Persons with Disabilities (DEPwD), MSJE",
            "short_purpose": "Supports students with >=40% benchmark disability pursuing Class XI to Master's/Diploma courses across India.",
            "overview": "Part of the September 2024 revised Central Sector Umbrella Scheme 'Scholarships for Students with Disabilities' offering 17,000 Post-Matric scholarships annually (50% earmarked for girls).",
            "benefits_summary": "Maintenance allowance, disability allowance, and tuition/fee reimbursement as per revised September 2024 DEPwD norms.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/DEPDGuidelines_1.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Revised September 2024 (NSP 2026-27 cycle open till 31-12-2026)",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Benchmark disability >= 40% with valid UDID / disability certificate",
                "Studying in Class XI, XII, Diploma, Bachelor's, or Master's degree",
                "Annual family income <= Rs. 2,50,000",
            ],
            "eligibility_summary": [
                "Indian national with benchmark disability (>= 40% as per RPwD Act, 2016) and valid UDID/UDID enrollment.",
                "Studying in Class XI, XII, post-matriculation Diploma/Certificate, Bachelor's, or Master's degree from recognized UGC/AICTE institutions.",
                "Annual parental/family income <= Rs. 2.5 lakh.",
                "Maximum two children with disabilities of the same parents eligible.",
            ],
            "application_steps": [
                "Obtain UDID card/enrollment and OTR ID.",
                "Apply online on NSP (scholarships.gov.in) under DEPwD Post-Matric Scholarship.",
                "Institute and State Nodal Officer verify disability, income, and enrollment.",
            ],
            "documents_checklist": [
                _req_doc("Valid Disability Certificate (>=40%) & UDID", "officially_required", "Under RPwD Act, 2016", "DEPwD Revised Guidelines Sept 2024 p.4"),
                _req_doc("Revenue Officer Income Certificate (<= Rs. 2.5 lakh/yr)", "officially_required", "", "DEPwD Revised Guidelines Sept 2024 p.5-6"),
                _req_doc("Previous class marksheet & current fee receipt", "officially_required", "", "DEPwD Revised Guidelines Sept 2024 p.6-7"),
            ],
            "eligibility_rules": [
                _rule("has_disability", "equals", True, "Benchmark disability", "Applicant must have a benchmark disability under RPwD Act 2016.", "DEPwD Guidelines p.4"),
                _rule("disability_percentage", "greater_than_or_equal", 40, "Minimum 40% disability", "Requires >= 40% disability.", "DEPwD Guidelines p.4"),
                _rule("annual_family_income", "less_than_or_equal", 250000, "Family income limit", "Annual parental/family income ceiling is Rs. 2,50,000.", "DEPwD Guidelines p.5"),
                _rule("education_level", "in", ["Class 11-12", "Diploma / ITI", "Undergraduate / Technical Degree", "Postgraduate"], "Post-Matric level (Class XI to PG)", "Covers Class XI, XII, Diploma, Bachelor's, and Master's degrees.", "DEPwD Guidelines p.5"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be enrolled in a recognized post-matric course.", "DEPwD Guidelines p.5, 7"),
            ],
            "source_documents": [
                _doc("doc_depd_g", "central-depd-pwd-postmatric", "DEPwD Revised Umbrella Scholarship Guidelines (Sept 2024)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/DEPDGuidelines_1.pdf", "central_depd_pwd_guidelines.pdf", "2024-09-25", "2024-25 onwards"),
                _doc("doc_depd_f", "central-depd-pwd-postmatric", "DEPwD Scholarship FAQs", "FAQ", "https://scholarships.gov.in/public/schemeGuidelines/DEPDFAQ.pdf", "central_depd_pwd_faq.pdf", "2024", "Ongoing"),
            ],
            "limitations_or_notes": "Separate Pre-Matric (Rs. 2.5L cap) and Top Class PwD (Rs. 8L cap) components also exist in the same PDF.",
        },
        # 16. Labour Welfare Scheme (Beedi/Cine/Mine)
        {
            "scheme_id": "central-labour-beedi-cine-postmatric",
            "scheme_name": "Financial Assistance for Education to Wards of Beedi/Cine/IOMC/LSDM Workers",
            "scheme_category": "Worker Welfare Scholarship",
            "government_level": "Central",
            "state": "All India",
            "responsible_department": "Ministry of Labour & Employment",
            "short_purpose": "Annual educational grants (Rs. 1,000 to Rs. 25,000) for dependent children of Beedi, Cine, and specified Mine workers.",
            "overview": "Provides DBT educational scholarships from Class I up to professional courses for wards of Beedi, Cine, Iron/Manganese/Chrome Ore (IOMC), and Limestone/Dolomite (LSDM) workers with at least 6 months of service.",
            "benefits_summary": "Rs. 1,000 (Class I–IV), Rs. 1,500 (V–VIII), Rs. 2,000 (IX–X), Rs. 3,000 (XI–XII), Rs. 6,000 (ITI/Polytechnic/Degree), Rs. 25,000 (Professional courses) per annum.",
            "official_source_url": "https://scholarships.gov.in/public/schemeGuidelines/Labour_Ministry_Guidelines_of_scholarhsips schemes.pdf",
            "application_portal_url": "https://scholarships.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "NSP 2026-27 cycle open 01-06-2026 to 31-12-2026",
            "deadlines_text": "NSP 2026-27 student application open 01-06-2026 to 31-12-2026.",
            "key_conditions_summary": [
                "Either parent must be a Beedi, Cine, IOMC, or LSDM worker (>= 6 months service)",
                "Monthly family income <= Rs. 10,000 (Beedi/supervisory Mine) or <= Rs. 8,000 (Cine); manual/clerical Mine workers have no wage cap",
                "Regular admission in recognized institution and passed last exam on first attempt",
            ],
            "eligibility_summary": [
                "Either parent must be a Beedi, IOMC, LSDM, or Cine worker with >= 6 months of service.",
                "Monthly income ceiling: Rs. 10,000/month (Rs. 1,20,000/yr) for Beedi and supervisory/managerial Mine workers; Rs. 8,000/month for Cine workers; manual/unskilled/skilled/clerical Mine workers eligible irrespective of wages.",
                "Passed last qualifying exam in the first attempt and studying regularly in a recognized institution.",
            ],
            "application_steps": [
                "Obtain Labour Welfare Worker Identity Card / employer service certificate.",
                "Register via OTR on NSP (scholarships.gov.in) and submit application.",
                "Verified by Institute and Labour Welfare Commissioner.",
            ],
            "documents_checklist": [
                _req_doc("Parent's Beedi/Cine/Mine Worker Identity Card & 6-month service proof", "officially_required", "", "Labour Ministry FAQ p.1"),
                _req_doc("Monthly Family Income Certificate", "officially_required", "Subject to worker category ceiling", "Labour Ministry FAQ p.1"),
                _req_doc("Previous exam marksheet (passed in first attempt)", "officially_required", "", "Labour Ministry FAQ p.1"),
            ],
            "eligibility_rules": [
                _rule("is_ward_of_beedi_cine_mine_worker", "equals", True, "Parent is a Beedi/Cine/IOMC/LSDM worker", "Requires at least one parent to be a Beedi, Cine, IOMC, or LSDM worker with >= 6 months service.", "Labour Ministry FAQ p.1"),
                _rule("annual_family_income", "less_than_or_equal", 120000, "Indicative annual income limit (Beedi/Supervisory Mine)", "Beedi/supervisory Mine ceiling is Rs. 10,000/month (~Rs. 1,20,000/yr); Cine ceiling is Rs. 8,000/month; manual Mine workers have no wage cap.", "Labour Ministry FAQ p.1"),
                _rule("education_status", "equals", "Enrolled / Studying", "Regular student", "Must have taken regular admission in a recognized institution.", "Labour Ministry FAQ p.1"),
            ],
            "source_documents": [
                _doc("doc_lab_g", "central-labour-beedi-cine-postmatric", "Labour Ministry Scholarship Guidelines (Hindi)", "PDF", "https://scholarships.gov.in/public/schemeGuidelines/Labour_Ministry_Guidelines_of_scholarhsips schemes.pdf", "central_labour_beedi_cine.pdf", "2024", "Ongoing"),
                _doc("doc_lab_f", "central-labour-beedi-cine-postmatric", "Labour Welfare Scholarship Official FAQs", "FAQ", "https://scholarships.gov.in/public/FAQ/MinistryofLabour_FAQ.pdf", "central_labour_beedi_cine_faq.pdf", "2024", "Ongoing"),
            ],
            "limitations_or_notes": "Parent's specific worker category (Beedi vs Cine vs manual Mine) determines exact wage exemptions and is verified by the Labour Welfare Commissioner.",
        },
        # 17. Rajasthan Swami Vivekananda Scholarship (SVS)
        {
            "scheme_id": "raj-swami-vivekananda-scholarship",
            "scheme_name": "Swami Vivekananda Scholarship for Academic Excellence (SVS — Rajasthan)",
            "scheme_category": "Higher Education & Study Abroad",
            "government_level": "State",
            "state": "Rajasthan",
            "responsible_department": "Department of College Education, Government of Rajasthan",
            "short_purpose": "Funds tuition and living expenses for Rajasthan-domicile students admitted to Top-50 THE World or Top-50 NIRF Indian universities.",
            "overview": "Flagship Rajasthan merit-cum-means scholarship offering 700 annual awards (100 for Top-50 global universities and 600 for Top-50 NIRF Indian universities / Top-10 stream institutes) across UG, PG, PhD, and Post-Doc levels.",
            "benefits_summary": "E1 (<Rs. 8L): 100% tuition (max Rs. 50L) + Rs. 12L/yr living (foreign) or Rs. 3L/yr (India); E2 (Rs. 8–25L): 85% tuition + Rs. 6L/yr (foreign) or Rs. 1.8L/yr (India); E3 (>Rs. 25L, foreign only): 70% tuition.",
            "official_source_url": "https://hte.rajasthan.gov.in/Website/DepartmentOfCollegeEducation/Images/3b11c0d3-d172-42b6-b101-c579562b4a03.pdf",
            "application_portal_url": "https://hte.rajasthan.gov.in/30992",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "2026-27 (FAQ verified alongside 2024-25 Guidelines)",
            "deadlines_text": "2026-27 Evaluation phases listed in FAQ: Phase 1 (20 Jul–05 Aug 2026), Phase 2 (21 Aug–07 Sep 2026); check hte.rajasthan.gov.in/30992 for latest notices.",
            "key_conditions_summary": [
                "Rajasthan State domicile & age < 35 years as on 1st July",
                "Minimum 65% marks (Indian universities, E1/E2 only) or 75% marks (Foreign universities, E1/E2/E3)",
                "Valid offer/admission letter from eligible Top-50 THE or Top-50 NIRF institution",
            ],
            "eligibility_summary": [
                "Must be a domicile/bonafide resident of Rajasthan and under 35 years of age as on 1st July.",
                "Minimum 65% marks in last qualifying exam for Top-50 NIRF Indian universities (E1 & E2 categories only, income <= Rs. 25 lakh) OR 75% marks for Top-50 THE World universities (E1, E2, E3).",
                "Valid offer/admission letter in UG, MBBS, PG, PhD, or Post-Doctoral programme (M.Phil not allowed).",
            ],
            "application_steps": [
                "Log in with Rajasthan SSOID and Jan Aadhaar on https://hte.rajasthan.gov.in/30992.",
                "Submit online application with offer letter, domicile, marksheets, and income/ITR/AIS-TIS records.",
                "After provisional selection, submit notarized indemnity bond, affidavit, and unconditional offer letter within 2 months.",
            ],
            "documents_checklist": [
                _req_doc("Jan Aadhaar Card & Rajasthan Bonafide/Domicile Certificate", "officially_required", "", "SVS FAQs p.1"),
                _req_doc("Valid Offer/Admission Letter from Top-50 THE or NIRF Institute", "officially_required", "", "SVS FAQs p.1"),
                _req_doc("Previous qualifying exam marksheet (>=65% India / >=75% Foreign)", "officially_required", "", "SVS FAQs p.1"),
                _req_doc("Gross Family Income Certificate (Executive Magistrate) + 3-yr AIS/TIS & ITR/Non-ITR Affidavit", "officially_required", "", "SVS FAQs p.1-2, 6"),
                _req_doc("Passport & Visa", "conditional", "Required after selection for foreign universities only", "SVS FAQs p.3"),
            ],
            "eligibility_rules": [
                _rule("state", "equals", "Rajasthan", "Rajasthan domicile", "Applicant must be a student of Rajasthan State domicile.", "SVS FAQs p.1"),
                _rule("age", "less_than", 35, "Age under 35 years", "Must be less than 35 years of age as on 1st July of the financial year.", "SVS FAQs p.1"),
                _rule("education_level", "in", ["Undergraduate / Technical Degree", "Postgraduate", "PhD / Research"], "Eligible degree level", "Covers UG/MBBS, PG, PhD, and Post-Doctoral programmes.", "SVS FAQs p.1"),
                _rule("previous_exam_percentage", "greater_than_or_equal", 65, "Minimum qualifying marks (65% India / 75% Foreign)", "Minimum 65% required for Indian NIRF Top-50 institutions and 75% for Foreign THE Top-50 institutions.", "SVS FAQs p.1"),
                _rule("annual_family_income", "less_than_or_equal", 2500000, "Income tier E1/E2 (<= Rs. 25 lakh for Indian; E3 >25L foreign only)", "E1 (<8L) and E2 (8–25L) apply to both Indian and foreign seats; E3 (>25L) applies only to foreign Top-50 seats.", "SVS FAQs p.1, 3"),
            ],
            "source_documents": [
                _doc("doc_svs_faq", "raj-swami-vivekananda-scholarship", "Swami Vivekananda Scholarship (SVS) Official FAQs 2026-27", "FAQ", "https://hte.rajasthan.gov.in/Website/DepartmentOfCollegeEducation/Images/3b11c0d3-d172-42b6-b101-c579562b4a03.pdf", "raj_svs_faq.pdf", "2026", "2026-27"),
                _doc("doc_svs_2425", "raj-swami-vivekananda-scholarship", "SVS Scheme Guidelines 2024-25", "PDF", "https://hte.rajasthan.gov.in/Website/DepartmentOfCollegeEducation/CONTENTFILES/Guidelines2024_25.pdf", "raj_svs_guidelines_2024_25.pdf", "2024-25", "2024-25"),
            ],
            "limitations_or_notes": "Note: The 2026-27 Guidelines PDF on HTE is a scanned image; rules above are verified from the 2026-27 official HTE SVS FAQ PDF.",
        },
        # 18. Rajasthan Post-Matric OBC/EBC/DNT (PM-YASASVI)
        {
            "scheme_id": "raj-pms-obc-ebc-dnt",
            "scheme_name": "Post-Matric Scholarship for OBC, EBC and DNT Students (Rajasthan)",
            "scheme_category": "State & Category Scholarship",
            "government_level": "State",
            "state": "Rajasthan",
            "responsible_department": "Social Justice & Empowerment Department (SJED), Govt. of Rajasthan (with MSJE)",
            "short_purpose": "Academic allowance and tuition fee reimbursement for Rajasthan OBC, EBC, and DNT students in post-matric courses.",
            "overview": "Implemented in Rajasthan under the PM-YASASVI Post-Matric framework published on SJE Rajasthan's scholarship portal, covering Class XI through PhD/Professional courses in recognized institutions.",
            "benefits_summary": "Annual total assistance of Rs. 20,000 (Group 1 professional), Rs. 13,000 (Group 2), Rs. 8,000 (Group 3), or Rs. 5,000 (Group 4 non-degree) plus Freeship Card benefit.",
            "official_source_url": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402081254332691.pdf",
            "application_portal_url": "https://sso.rajasthan.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "2021-22 to 2025-26 (uploaded by SJE Rajasthan Feb 2024)",
            "deadlines_text": "Check SJE Rajasthan scholarship portal / sso.rajasthan.gov.in for active academic year dates.",
            "key_conditions_summary": [
                "Rajasthan domicile belonging to OBC, EBC, or DNT category",
                "Annual family/parental income <= Rs. 2,50,000",
                "Studying in recognized post-matriculation course (Class XI to PhD)",
            ],
            "eligibility_summary": [
                "Permanent resident/domicile of Rajasthan belonging to OBC, EBC, or DNT categories.",
                "Total parental/family income (combined with employed student's income) must not exceed Rs. 2.50 lakh per annum.",
                "Passed Matriculation or higher exam and enrolled in a recognized post-matric course (AISHE/UDISE-listed institution; non-management quota).",
                "Up to 2 boys per family (no limit for girls).",
            ],
            "application_steps": [
                "Log into Rajasthan SSO Portal (sso.rajasthan.gov.in) using Jan Aadhaar / Aadhaar.",
                "Open SJMS Scholarship Portal and submit Post-Matric Scholarship application with Freeship Card/admission details.",
                "Verify at Institution and District SJED office.",
            ],
            "documents_checklist": [
                _req_doc("Jan Aadhaar & Domicile Certificate (Rajasthan)", "officially_required", "", "SJE PageID=81 / PM-YASASVI Guidelines p.14"),
                _req_doc("OBC / EBC / DNT Caste Certificate", "officially_required", "", "PM-YASASVI Guidelines p.14"),
                _req_doc("Income Certificate (<= Rs. 2.50 lakh/yr)", "officially_required", "Taken once at course admission", "PM-YASASVI Guidelines p.15-16"),
                _req_doc("Previous marksheet & fee receipt / Freeship Card", "officially_required", "", "PM-YASASVI Guidelines p.14, 18"),
            ],
            "eligibility_rules": [
                _rule("state", "equals", "Rajasthan", "Rajasthan domicile", "Awarded by the State Government where the applicant is permanently settled (Rajasthan).", "PM-YASASVI Guidelines p.12, 14"),
                _rule("social_category", "in", ["OBC", "EBC", "DNT", "MBC"], "OBC/EBC/DNT category", "Must belong to OBC, EBC, or DNT categories.", "PM-YASASVI Guidelines p.14"),
                _rule("annual_family_income", "less_than_or_equal", 250000, "Family income limit", "Annual family income must not exceed Rs. 2,50,000.", "PM-YASASVI Guidelines p.15-16"),
                _rule("education_level", "in", ["Class 11-12", "Diploma / ITI", "Undergraduate / Technical Degree", "Postgraduate", "PhD / Research"], "Post-matriculation course", "Covers recognized post-matriculation/post-secondary courses.", "PM-YASASVI Guidelines p.12, 14"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be enrolled in a recognized institution.", "PM-YASASVI Guidelines p.14"),
            ],
            "source_documents": [
                _doc("doc_raj_pms_obc", "raj-pms-obc-ebc-dnt", "PM-YASASVI OBC/EBC/DNT Guidelines (SJE Rajasthan Portal)", "PDF", "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402081254332691.pdf", "raj_pms_obc_yasasvi.pdf", "2024-02-08", "2021-22 to 2025-26"),
            ],
            "limitations_or_notes": "Management quota and spot-admission seats without merit/fee-committee approval are excluded.",
        },
        # 19. Rajasthan Post-Matric ST Scholarship
        {
            "scheme_id": "raj-pms-st",
            "scheme_name": "Post-Matric Scholarship for Scheduled Tribe (ST) Students (Rajasthan)",
            "scheme_category": "State & Category Scholarship",
            "government_level": "State",
            "state": "Rajasthan",
            "responsible_department": "Social Justice & Empowerment Department (SJED), Govt. of Rajasthan (with MoTA)",
            "short_purpose": "Tuition fee reimbursement and stipend for Rajasthan ST students pursuing Class XI to Postgraduate courses.",
            "overview": "Implemented in Rajasthan per Ministry of Tribal Affairs Post-Matric Scholarship Regulations (applicable from 01-04-2022) hosted on SJE Rajasthan's scholarship page.",
            "benefits_summary": "Compulsory non-refundable tuition/exam fees plus academic/maintenance stipend based on course group and hosteller/day-scholar status.",
            "official_source_url": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402081254549787.pdf",
            "application_portal_url": "https://sso.rajasthan.gov.in/",
            "verification_status": "verified",
            "date_last_verified": VERIFIED_DATE,
            "academic_year_or_period": "Applicable from 01-04-2022 (hosted on SJE PageID=81)",
            "deadlines_text": "Check SJE Rajasthan / sso.rajasthan.gov.in for current academic year last date.",
            "key_conditions_summary": [
                "Rajasthan domicile belonging to Scheduled Tribe (ST)",
                "Annual family income <= Rs. 2,50,000",
                "Pursuing Class XI to Postgraduate course in recognized institution",
            ],
            "eligibility_summary": [
                "Belongs to Scheduled Tribe (ST) and domiciled in Rajasthan.",
                "Passed Matriculation or higher examination and pursuing recognized post-matric course (Class XI to PG).",
                "Annual family income from all sources must not exceed Rs. 2.50 lakh.",
                "Not receiving any other scholarship.",
            ],
            "application_steps": [
                "Apply online via Rajasthan SSO Portal (sso.rajasthan.gov.in) under SJMS Scholarship.",
                "Institute Nodal Officer and District/State Nodal Officer verify ST, income, and fee records.",
            ],
            "documents_checklist": [
                _req_doc("ST Caste Certificate & Rajasthan Domicile", "officially_required", "", "PMS ST Regulations p.3, 12"),
                _req_doc("Income Certificate (<= Rs. 2.50 lakh/yr)", "officially_required", "", "PMS ST Regulations p.3, 5"),
                _req_doc("Previous exam marksheet & fee receipt", "officially_required", "", "PMS ST Regulations p.3, 12"),
            ],
            "eligibility_rules": [
                _rule("state", "equals", "Rajasthan", "Rajasthan domicile", "Awarded by the applicant's domicile State Government (Rajasthan).", "PMS ST Regulations p.3"),
                _rule("social_category", "equals", "ST", "ST category", "Student must belong to a Scheduled Tribe (ST).", "PMS ST Regulations p.3"),
                _rule("annual_family_income", "less_than_or_equal", 250000, "Family income limit", "Family income from all sources must not exceed Rs. 2,50,000 per annum.", "PMS ST Regulations p.3"),
                _rule("education_level", "in", ["Class 11-12", "Diploma / ITI", "Undergraduate / Technical Degree", "Postgraduate"], "Class XI to PG course", "Covers recognized post-matric courses from Class XI to Postgraduate level.", "PMS ST Regulations p.3"),
                _rule("education_status", "equals", "Enrolled / Studying", "Active enrollment", "Must be studying in a recognized post-matric institution.", "PMS ST Regulations p.3-4"),
            ],
            "source_documents": [
                _doc("doc_raj_pms_st", "raj-pms-st", "Post-Matric Scholarship for ST Students Regulations (SJE Rajasthan)", "PDF", "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402081254549787.pdf", "raj_pms_st_guidelines.pdf", "2022-04-01", "2022-23 onwards"),
            ],
            "limitations_or_notes": "Students admitted to the 252 Top Class institutes under MoTA's Top Class ST Scheme apply there instead of PMS.",
        },
    ]
    return schemes


def main() -> None:
    schemes = build_schemes()
    validated = [SchemeDetail.model_validate(s).model_dump() for s in schemes]
    out_path = PROJECT_ROOT / "data" / "metadata" / "schemes_manifest.json"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "schema_version": "1.0",
        "last_verified": VERIFIED_DATE,
        "total_schemes": len(validated),
        "schemes": validated,
    }
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Validated and wrote {len(validated)} schemes to {out_path}")


if __name__ == "__main__":
    main()
