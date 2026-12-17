# Deterministic Eligibility Engine

## 1. Why Eligibility Must Be Rule-Based (Not LLM-Based)
Government scheme eligibility involves strict numeric thresholds (e.g., `annual_family_income <= 450000`, `disability_percentage >= 40`, `age < 30`) and legal conditions. LLMs are probabilistic text generators—they can misread comparisons, treat missing fields as satisfied, or give inconsistent answers across runs.

In SchemeSaathi, `app/backend/services/eligibility_engine.py` has **zero imports** from LangChain or Gemini.

## 2. How Rules Are Represented
Rules are validated by Pydantic models in `app/backend/schemas/scheme.py` and stored as JSON inside SQLite (`schemes.eligibility_rules_json`):

- **`LeafRule`**: Checks one `UserProfile` field with an explicit operator (`equals`, `not_equals`, `in`, `not_in`, `greater_than`, `greater_than_or_equal`, `less_than`, `less_than_or_equal`, `between`), `mandatory` flag, `verified` flag, plain-language description, and `source_reference` (e.g., `"CSSS Guidelines p.2"`).
- **`RuleGroup`**: Combines child `LeafRule` or nested `RuleGroup` nodes using `ALL` (logical AND) or `ANY` (logical OR). For example, `central-free-coaching-sc-obc-pmcares` uses `ANY` to express: *(SC/OBC with income <= Rs. 8 lakh) OR (PM CARES Children beneficiary)*.

No `eval()` or dynamic Python execution is ever used.

## 3. Condition-Level Evaluation: `PASS`, `FAIL`, `UNKNOWN`
For each rule node:
1. If `verified == False` -> **`UNKNOWN`** (unverified official criteria never pass or fail).
2. If the user left the field blank or selected `"Prefer not to say"` (`None`) -> **`UNKNOWN`**. Missing data **never** silently passes.
3. Otherwise, `_compare_values()` runs the deterministic operator and returns **`PASS`** or **`FAIL`**.

For `RuleGroup`:
- **`ALL`**: `FAIL` if any child fails; else `UNKNOWN` if any child is unknown; else `PASS`.
- **`ANY`**: `PASS` if any child passes; else `UNKNOWN` if any child is unknown; else `FAIL`.

## 4. Scheme-Level Outcomes
`evaluate_scheme()` produces one of four exact outcomes:
1. **`Eligible based on available criteria`**: `verification_status == "verified"`, zero mandatory `FAIL`s, and zero mandatory `UNKNOWN`s.
2. **`Potentially eligible / More information needed`**: Zero mandatory `FAIL`s, at least some criteria pass (or scheme is `partially_verified`), and one or more mandatory criteria are `UNKNOWN`.
3. **`Not eligible based on stated criteria`**: At least one verified mandatory criterion evaluates to `FAIL`.
4. **`Unable to determine`**: The scheme is marked `unverified`, has no rules, all mandatory rules are unverified, or insufficient profile fields were provided to evaluate any mandatory rule.
