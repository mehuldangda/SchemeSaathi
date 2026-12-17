# Discovery-First Workflow & Deterministic Eligibility Engine

## 1. Two-Stage User Journey: Discovery First -> Follow-Up Verification

Forcing users to answer 12–15 demographic questions up front creates friction and causes cautious rejections on minor gaps. SchemeSaathi uses a transparent two-stage deterministic flow powered by the same zero-LLM rule engine:

1. **Stage 1 — Minimal Profile Discovery (`POST /eligibility/discover`):**
   - Required: **State of residence** (or *"Central Schemes Only (Skip State)"*).
   - Optional: **Age**, **Social category**, **Student status**, **Annual family income** (never defaulting missing income to `0`).
   - Classifies all applicable schemes into 4 clear buckets without arbitrary match percentages or ML scoring:
     - **Matches Your Profile:** All mandatory conditions resolve to `PASS` (preliminary match, not government approval).
     - **May Apply — More Details Needed:** Rule tree resolves to `UNKNOWN` with no failures; displays exact unresolved user fields.
     - **Not Eligible / Does Not Match:** At least one mandatory condition definitively resolves to `FAIL` (collapsed by default in UI with exact failing reason).
     - **Unable to Assess:** Official source/rules are incomplete or unverified (`verification_status == "unverified"` or empty rules)—does not prompt the user for personal inputs.
2. **Stage 2 — Scheme-Specific Follow-Up (`POST /eligibility/check/{scheme_id}`):**
   - Clicking **Check Eligibility** walks the selected scheme's rule tree with three-valued logic (`collect_unresolved_fields()` in `app/backend/services/discovery_service.py`), skipping any already-answered field and any irrelevant/failed branch of satisfied/failed `ANY` groups.
   - Maps remaining field keys (`12` verified fields total across active rules) via `FIELD_REGISTRY` (`app/backend/services/field_registry.py`) into one compact UI form.
   - Submitting merges answers into session state and refreshes both the scheme verdict and overall discovery results.

## 2. Three-Valued Rule Tree & Recursive Evaluation

`app/backend/services/eligibility_engine.py` has **zero imports** from LangChain or Groq.

- **`LeafRule` (9 safe operators, zero `eval()`):**
  `equals`, `not_equals`, `in`, `not_in`, `greater_than`, `greater_than_or_equal`, `less_than`, `less_than_or_equal`, `between`
- **`RuleGroup` (`ALL` / `ANY`):**
  - `ALL`: `FAIL` if any child fails -> else `UNKNOWN` if any child is `UNKNOWN` -> else `PASS`.
  - `ANY`: `PASS` if any child passes -> else `UNKNOWN` if any child is `UNKNOWN` -> else `FAIL`.
  *(Example: `central-free-coaching-sc-obc-pmcares` uses `ANY` combining SC/OBC `<= ₹8L` OR orphan/PM CARES child—if a candidate is `ST`, Branch 1 fails, so the engine asks ONLY the PM CARES branch rather than asking for family income unnecessarily.)*

## 3. Regression Verification Cases

- **AICTE Pragati Technical Degree (`central-aicte-pragati-degree`):**
  - Discovery with State + Income + Student reveals missing `[gender, education_level]`.
  - Providing `Gender = Male` immediately returns `Not Eligible / Does Not Match` (`FAIL` on `Female applicant`).
  - Providing `Gender = Female` asks only `education_level`. Passing `Undergraduate / Technical Degree` completes machine-checkable criteria (`Matches Your Profile`) while displaying official institutional verification notes (`limitations_or_notes` reminding applicants that AICTE college approval and max 2 girl children per family are verified at institute/DTE level).
- **Rajasthan ST Student (`raj-pms-st`):**
  - Selecting `Rajasthan` + `ST` narrows category-exclusive schemes cleanly (`raj-pms-st` in `May Apply`, `raj-pms-obc-ebc-dnt` & SC schemes collapsed in `Not Eligible`).
