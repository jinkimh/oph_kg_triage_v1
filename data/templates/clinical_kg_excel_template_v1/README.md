# Clinical KG Excel Template (v1)

Use these CSV files as Excel sheets in one workbook.

Detailed field descriptions are in:
- `FIELD_DICTIONARY.md`

Suggested workbook sheet order:
1. `01_symptom_catalog_template.csv`
2. `02_disease_catalog_template.csv`
3. `03_reference_library_template.csv`
4. `04_required_exams_template.csv`
5. `05_exam_indicators_template.csv`
6. `06_treatment_guidelines_template.csv`
7. `07_followup_outcomes_template.csv`
8. `08_disease_code_mapping_template.csv`

## Key relationships
- `symptom_id`: primary key for symptom catalog, referenced by disease/reference sheets.
- `disease_id`: primary key for disease catalog, referenced by exam/treatment/follow-up sheets.
- `ref_id`: primary key for reference library, referenced by disease/exam/indicator/treatment sheets.
- `exam_id`: primary key for required exams, referenced by exam indicators sheet.
- `mapping_id`: primary key for disease-code mapping rows.

## List fields format
For multi-value fields, use pipe `|` separator.
- Example: `D012|D018|D021`

## Recommended controlled vocabularies
- `triage_level`: `ER_NOW`, `SAME_DAY`, `URGENT`, `ROUTINE`, `SELF_CARE`
- `publication_type`: `guideline`, `systematic_review`, `meta_analysis`, `rct`, `cohort`, `case_series`, `expert_opinion`
- `required_level`: `mandatory`, `recommended`, `optional`
- `exam_type`: `history`, `physical`, `lab`, `imaging`, `procedure`, `functional`
- `evidence_level`: `A`, `B`, `C`, `D`
- `recommendation_strength`: `strong`, `moderate`, `weak`
- `code_system`: `ICD10`, `KCD`, `ICD11`, `SNOMED_CT`, `UMLS_CUI`, `MESH`, `ORPHANET`, `OMIM`
