# WORKFLOW_STATE

## Meta
- run_id:            <uuid hoặc timestamp>
- cli:               <claude-code | opencode | pi | oh my pi | agy-cli>
- started_at:        <ISO8601>
- user_goal:         <1 câu>
- success_criteria:  <bullet>
- capabilities:      <danh sách capability đã bind, hoặc "fallback: single-context">

## Tasks
| task_id | objective | assigned_to | status | done_criteria | escalate_if | output_ref |
|---------|-----------|-------------|--------|----------------|-------------|------------|
| T1      |           |             | todo   |                |             |            |

Trạng thái hợp lệ: `todo` → `in_progress` → `done` | `blocked` | `escalated` | `failed`

## Decisions
- <thời điểm> — <quyết định> — <lý do>

## Risks / open questions
- <mô tả> — <mức độ> — <cách xử lý>

## Quality gate (điền trước khi kết thúc)
- [ ] Mọi task có trạng thái cuối
- [ ] Kết quả khớp success_criteria
- [ ] Không vi phạm điều cấm
- [ ] Rủi ro/giả định đã nêu
- [ ] Capabilities đã ghi; fallback đã báo
