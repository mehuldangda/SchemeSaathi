# Deterministic Rule-Based Eligibility Engine

## 1. Why Eligibility Evaluation Cannot Be Left to an LLM

Government scholarships and welfare schemes enforce non-negotiable numeric cutoffs (for instance, parental income `<= ₹4,50,000`, `<= ₹2,50,000`, or `<= ₹8,00,000`; disability percentage `>= 40%`; minimum Class 12 marks `>= 80%`) and compound category clauses. Probabilistic language models can miscompare thresholds, assume missing details pass, or give non-reproducible verdicts across identical runs.

`app/backend/services/eligibility_engine.py` has **zero LLM imports** and evaluates structured rules deterministically in pure Python.

## 2. Rule Schema (`app/backend/schemas/scheme.py`)

Rules are validated at load and seed time via Pydantic v2 models and stored as JSON in SQLite (`schemes.eligibility_rules_json`):

- **`LeafRule`**: Evaluates a single `UserProfile` attribute using one of 9 explicit operators—never `eval()` or arbitrary code strings:
  `equals`, `not_equals`, `in`, `not_in`, `greater_than`, `greater_than_or_equal`, `less_than`, `less_than_or_equal`, `between`
- **`RuleGroup`**: Recursively combines child `LeafRule` or `RuleGroup` nodes under:
  - `ALL` (logical AND — every child must satisfy)
  - `ANY` (logical OR — at least one child satisfies)
  For example, `central-free-coaching-sc-obc-pmcares` uses an `ANY` group combining *(SC or OBC with family income `<= ₹8,00,000`)* OR *(PM CARES Children beneficiary)*.

Every rule carries `mandatory`, `verified`, `label`, `description`, and `source_reference` (e.g., `"CSSS Guidelines p.2"`).

## 3. Condition Status: `PASS`, `FAIL`, `UNKNOWN`

`_evaluate_leaf()` applies three strict rules:
1. If `rule.verified == False` -> **`UNKNOWN`** (unverified rules never pass or fail).
2. If `profile_dict.get(rule.field)` is `None` (unanswered or normalized from `"Prefer not to say"` / `"Not specified"`) -> **`UNKNOWN`**. Missing profile input **never** silently counts as passing.
3. Otherwise `_compare_values()` runs the deterministic comparison -> **`PASS`** or **`FAIL`**.

`_evaluate_node()` aggregates `RuleGroup` children cleanly:
- **`ALL`**: any `FAIL` -> `FAIL`; else any `UNKNOWN` -> `UNKNOWN`; else `PASS`.
- **`ANY`**: any `PASS` -> `PASS`; else any `UNKNOWN` -> `UNKNOWN`; else `FAIL`.

## 4. Progressive Disclosure & Student Profile Synchronization

`UserProfile` (`app/backend/schemas/profile.py`) keeps the UI compact using 5 core inputs (`age`, `state`, `annual_family_income`, `social_category`, `is_student`) plus conditional/optional fields (`gender`, `education_level`, `previous_exam_percentage`, `disability_status`, `disability_percentage`, `residence_type`, `is_minority`, `is_orphan_or_single_parent_child`, `is_pm_cares_child`, `is_ward_of_armed_forces_or_paramilitary`, `is_ward_of_beedi_cine_mine_worker`). A Pydantic `model_validator` (`sync_student_status`) automatically sets `education_status` from `is_student` when `education_status` is unset (`True -> "Enrolled / Studying"`, `False -> "Not Enrolled"`).

## 5. Scheme-Level Outcomes

`evaluate_scheme()` assigns exactly one of four outcomes:
1. **`Eligible based on available criteria`**: `verification_status == "verified"`, zero mandatory `FAIL`s, and zero mandatory `UNKNOWN`s.
2. **`Potentially eligible / More information needed`**: Zero mandatory `FAIL`s, with one or more mandatory `UNKNOWN`s (when at least one condition passed, or scheme is `partially_verified`).
3. **`Not eligible based on stated criteria`**: One or more verified mandatory criteria evaluated to `FAIL`.
4. **`Unable to determine`**: Scheme is `unverified`, has no rules, all mandatory rules are unverified, or insufficient user data was supplied to decide any condition (`passed_count == 0` and `failed_count == 0`).

All responses explicitly state that results are preliminary and informational only.
