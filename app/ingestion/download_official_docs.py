"""Official government document downloader for SchemeSaathi."""

from __future__ import annotations

import concurrent.futures
import logging
from pathlib import Path

import requests

from app.backend.config import PROJECT_ROOT

logger = logging.getLogger(__name__)

RAW_DIR = PROJECT_ROOT / "data" / "raw_documents"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) SchemeSaathi/1.0"}

OFFICIAL_SOURCES: dict[str, str] = {
    # Central NSP Guidelines & FAQs
    "central_csss_guidelines.pdf": "https://scholarships.gov.in/public/schemeGuidelines/CSSS_GUIDLINES_07022024_updated.pdf",
    "central_csss_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/FAQ_DOHE_CSSS.pdf",
    "central_nmmss_guidelines.pdf": "https://scholarships.gov.in/public/schemeGuidelines/NMMSSGuidelines.pdf",
    "central_nmmss_faq.pdf": "https://scholarships.gov.in/public/FAQ/NMSSS_FAQ.pdf",
    "central_aicte_pragati_degree.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2010_G.pdf",
    "central_aicte_pragati_degree_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2010_F.pdf",
    "central_aicte_pragati_diploma.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2011_G.pdf",
    "central_aicte_pragati_diploma_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2011_F.pdf",
    "central_aicte_saksham_degree.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2012_G.pdf",
    "central_aicte_saksham_degree_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2012_F.pdf",
    "central_aicte_saksham_diploma.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2013_G.pdf",
    "central_aicte_saksham_diploma_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_2013_F.pdf",
    "central_aicte_swanath_degree.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3039_G.pdf",
    "central_aicte_swanath_degree_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3039_F.pdf",
    "central_aicte_swanath_diploma.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3038_G.pdf",
    "central_aicte_swanath_diploma_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/AICTE/AICTE_3038_F.pdf",
    "central_ugc_pg_guidelines.pdf": "https://scholarships.gov.in/public/schemeGuidelines/Guidelines_NATIONAL_SCHOLARSHIP_FOR_POSTGRADUATE_STUDIES_UGC_2324.pdf",
    "central_ugc_pg_faq.pdf": "https://scholarships.gov.in/public/FAQ/FAQ_NSPG.pdf",
    "central_top_class_sc_guidelines.pdf": "https://scholarships.gov.in/public/schemeGuidelines/Top_Class_Education_Scheme_2018.pdf",
    "central_top_class_sc_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/Top_Class_Education_Scheme_2018_FAQ.pdf",
    "central_pm_yasasvi_school_obc.pdf": "https://scholarships.gov.in/public/schemeGuidelines/3061_G.pdf",
    "central_pm_yasasvi_college_obc.pdf": "https://scholarships.gov.in/public/schemeGuidelines/ApprovedmodifieddraftofTopClassCollege.pdf",
    "central_free_coaching_sc_obc_pmcares.pdf": "https://scholarships.gov.in/public/schemeGuidelines/guid_3108.pdf",
    "central_free_coaching_sc_obc_pmcares_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/faq_3108.pdf",
    "central_tribal_topclass_st.pdf": "https://scholarships.gov.in/public/schemeGuidelines/tribalfellowshipguideline.pdf",
    "central_tribal_topclass_st_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/tribalfellowshipfaq.pdf",
    "central_depd_pwd_guidelines.pdf": "https://scholarships.gov.in/public/schemeGuidelines/DEPDGuidelines_1.pdf",
    "central_depd_pwd_faq.pdf": "https://scholarships.gov.in/public/schemeGuidelines/DEPDFAQ.pdf",
    "central_labour_beedi_cine.pdf": "https://scholarships.gov.in/public/schemeGuidelines/Labour_Ministry_Guidelines_of_scholarhsips schemes.pdf",
    "central_labour_beedi_cine_faq.pdf": "https://scholarships.gov.in/public/FAQ/MinistryofLabour_FAQ.pdf",
    # Rajasthan HTE & SJE Official Documents
    "raj_svs_guidelines_2024_25.pdf": "https://hte.rajasthan.gov.in/Website/DepartmentOfCollegeEducation/CONTENTFILES/Guidelines2024_25.pdf",
    "raj_svs_faq.pdf": "https://hte.rajasthan.gov.in/Website/DepartmentOfCollegeEducation/Images/3b11c0d3-d172-42b6-b101-c579562b4a03.pdf",
    "raj_pms_obc_yasasvi.pdf": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402081254332691.pdf",
    "raj_pms_st_guidelines.pdf": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402081254549787.pdf",
    "raj_ambedkar_dbt_manual_2024.pdf": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202402151518206193.pdf",
    "raj_ambedkar_dbt_guidelines_2021_scanned.pdf": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202107061604065219.pdf",
    "raj_anuprati_coaching_2021_scanned.pdf": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202107061215060698.pdf",
    "raj_anuprati_page86.html": "https://sje.rajasthan.gov.in/Default.aspx?PageID=86",
    "raj_anuprati_revised_page173.html": "https://sje.rajasthan.gov.in/Default.aspx?PageID=173",
    "raj_palanhar_order_2023_scanned.pdf": "https://sje.rajasthan.gov.in/siteadmin/Uploads/202308212258132944.pdf",
    "raj_palanhar_page349.html": "https://sje.rajasthan.gov.in/Default.aspx?PageID=349",
}


def download_one(filename: str, url: str, target_dir: Path = RAW_DIR, overwrite: bool = False) -> tuple[str, str, int]:
    """Download one official document if not already present."""
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / filename
    if out_path.exists() and not overwrite and out_path.stat().st_size > 0:
        return filename, "cached", out_path.stat().st_size

    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.raise_for_status()
    out_path.write_bytes(resp.content)
    return filename, "downloaded", len(resp.content)


def download_all(overwrite: bool = False) -> list[tuple[str, str, int]]:
    """Download all official scheme source files concurrently."""
    results: list[tuple[str, str, int]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=6) as executor:
        futures = {
            executor.submit(download_one, fname, url, RAW_DIR, overwrite): fname
            for fname, url in OFFICIAL_SOURCES.items()
        }
        for fut in concurrent.futures.as_completed(futures):
            fname = futures[fut]
            try:
                results.append(fut.result())
            except Exception as exc:
                logger.error("Failed to download %s: %s", fname, exc)
                results.append((fname, f"error: {exc}", 0))
    return sorted(results)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    summary = download_all()
    for fname, status, size in summary:
        print(f"{fname}: {status} ({size:,} bytes)")
