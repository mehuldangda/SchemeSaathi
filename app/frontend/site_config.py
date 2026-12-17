"""Central site configuration, branding assets, links, and disclaimers for SchemeSaathi."""

from __future__ import annotations

from pathlib import Path

APP_NAME = "SchemeSaathi"
APP_TITLE = "SchemeSaathi | Government Scheme Assistant"
APP_SUBTITLE = "Government Scheme Discovery & Eligibility Assistant"

ASSETS_DIR = Path(__file__).resolve().parent / "assets"
LOGO_SVG_PATH = ASSETS_DIR / "schemesaathi_logo.svg"
LOGO_PNG_PATH = ASSETS_DIR / "schemesaathi_logo.png"
FAVICON_PNG_PATH = ASSETS_DIR / "schemesaathi_favicon_64.png"
FAVICON_ICO_PATH = ASSETS_DIR / "schemesaathi_favicon.ico"

AUTHOR_NAME = "Mehul Dangda"
AUTHOR_ROLE = "B.Tech IT Undergrad · SKIT Jaipur"
GITHUB_URL = "https://github.com/mehuldangda"
PROJECT_REPO_URL = "https://github.com/mehuldangda/SchemeSaathi"
PORTFOLIO_URL = "https://mehuldangda.vercel.app/"
LINKEDIN_URL = "https://linkedin.com/in/mehuldangda"
CONTACT_EMAIL = "mehuldangda@gmail.com"

DISCLAIMER_TEXT = (
    "SchemeSaathi is an independent educational project, not an official government portal. "
    "Eligibility results are preliminary and informational. Always verify final requirements, "
    "benefits, deadlines, and approvals with the responsible government department."
)

OFFICIAL_PORTALS = [
    ("myScheme (GoI)", "https://www.myscheme.gov.in/"),
    ("National Scholarship Portal", "https://scholarships.gov.in/"),
    ("Rajasthan SJE", "https://sje.rajasthan.gov.in/"),
    ("Rajasthan HTE", "https://hte.rajasthan.gov.in/30992"),
]
