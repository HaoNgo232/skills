---
name: fact-check
description: Verify figures, dates, names, metrics, and claims in documents, presentations, or text against independent sources. Use when asked to fact-check, verify claims or statistics, check data accuracy, detect discrepancies, or audit facts before publishing ("fact-check", "kiểm chứng", "check thông tin", "xác minh số liệu").
metadata:
  version: 2.0.0
  source: https://github.com/genspark-ai/genoffice
---

# Fact Check

Verify factual statements, figures, dates, names, and assertions against independent sources. Trace claims to primary evidence, detect discrepancies, and deliver corrections.

## Workflow

### 1. Extract Verifiable Claims
Break the target text into atomic, testable claims across four categories:
- **Figures & Metrics**: Quantities, financial values, percentages, statistics, formulas.
- **Dates & Chronology**: Event dates, milestones, deadlines, time sequences.
- **Names & Entities**: People, company names, product names, titles, locations.
- **Claims & Attributions**: Quotes, superlatives, historical events, causal statements.

### 2. Multi-Round Cross-Checking
For each claim, retrieve primary and authoritative secondary sources:
- Search with at least two distinct query formulations per claim.
- Prioritize primary documentation: official filings, government datasets, corporate releases, academic publications, direct transcripts.
- **Two-source consensus**: A figure, date, or entity counts as verified only when at least two independent, reliable sources agree.
- **Conflict detection**: When independent sources disagree, record the conflicting figures and their respective sources; do not pick one arbitrarily.

### 3. Assign Claim Verdicts
Categorize each claim under one of four explicit verdicts:
- **VERIFIED**: Confirmed by two or more independent sources. Includes matching citations.
- **DISPUTED**: Conflicting figures or interpretations exist across credible sources. Report the range/variance.
- **REFUTED**: Contradicted by authoritative evidence or demonstrably false. State the counter-evidence.
- **UNVERIFIED**: Insufficient independent evidence found. Mark clearly as "could not be verified" or "TBD"; never fabricate a source.

### 4. Produce Audit & Corrections
Deliver a structured verification audit:
- **Summary**: Total claims audited, breakdown by verdict (Verified / Disputed / Refuted / Unverified).
- **Findings Table / Itemized Audit**:
  - Target claim (quoted verbatim).
  - Status verdict.
  - Evidence & source URL(s).
  - Exact correction or recommended replacement text.
- **Clean Separation**: Keep user-provided assumptions, calculated values, and externally verified facts clearly distinguished.

## Rules & Standards

- **Provenance First**: Never invent dates, numbers, or sources. If a datum cannot be corroborated, label it "unverified" or "TBD".
- **Distinguish Calculations**: Mathematical deductions (e.g. remaining budget = total - spent) must balance; verify arithmetic separately from sourced inputs.
- **No Unverifiable Assumptions**: Projections or speculative statements must be marked as assumptions, not facts.
- **Language Matching**: Output the final audit and corrections in the user's requested language.

## Completion Criterion

Every extracted claim has an assigned verdict, supporting citations, and concrete corrections for any error found.
