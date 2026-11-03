# Eval report — {{SKILL_NAME}} — iteration {{ITERATION}}

- Ngày: {{DATE}}
- Chế độ: {{MODE}} (quick/full)
- Eval: {{EVAL_IDS}}
- Người chấm: grader độc lập + orchestrator kiểm chứng
- Ngưỡng chốt trước: `delta_min` = {{DELTA_MIN}}, `cost_max` = {{COST_MAX}}

## Kết quả

| Eval | Config | Passed | Total | Pass rate |
|---|---|---:|---:|---:|
| {{EVAL_ID}} | with_skill | {{PASSED}} | {{TOTAL}} | {{RATE}} |
| {{EVAL_ID}} | baseline | {{PASSED}} | {{TOTAL}} | {{RATE}} |

## Từng expectation

| # | Expectation | Baseline | With skill | Delta | Evidence |
|---:|---|---|---|---|---|
| 1 | {{TEXT}} | {{PASS_FAIL}} | {{PASS_FAIL}} | {{SAME_IMPROVED_REGRESSED}} | {{EVIDENCE}} |

Regressions: {{REGRESSION_COUNT}} — {{REGRESSION_LIST_OR_NONE}}

## Chi phí

| Config | Tokens | Thời gian | Credit |
|---|---:|---:|---:|
| with_skill | {{TOKENS}} | {{SECONDS}} | {{CREDIT}} |
| baseline | {{TOKENS}} | {{SECONDS}} | {{CREDIT}} |

## Phát hiện ngoài expectation

- {{FINDING_1}}
- {{FINDING_2}}

## Điều eval này KHÔNG chứng minh

- {{LIMIT_1}}
- {{LIMIT_2}}

## Verdict

**{{KEEP_REWRITE_DROP}}** — {{VERDICT_REASON}}

- Delta: {{DELTA}} (ngưỡng {{DELTA_MIN}}) — {{MET_OR_MISSED}}
- Regression: {{REGRESSION}}
- Portability: {{PORTABILITY}}
- Cost: {{COST}} (trần {{COST_MAX}})
