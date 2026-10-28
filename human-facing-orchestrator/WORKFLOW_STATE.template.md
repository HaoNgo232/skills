# WORKFLOW_STATE

## Meta
- run_id:            <uuid hoặc timestamp>
- cli:               <claude-code | opencode | pi | oh my pi | agy-cli>
- started_at:        <ISO8601>
- user_goal:         <1 câu>
- success_criteria:  <bullet>
- capabilities:      <danh sách capability đã bind, hoặc "fallback: single-context">

## Tasks
| task_id | objective | assigned_to | status | done_criteria | escalate_if | write_set | output_ref |
|---------|-----------|-------------|--------|---------------|-------------|-----------|------------|
| T1      |           |             | todo   |               |             |           |            |

Trạng thái hợp lệ: `todo` → `in_progress` → `done` | `blocked` | `escalated` | `failed`

## Locks
| resource | held_by (task_id) | since |
|----------|-------------------|-------|

## Verification
| task_id | base_rev | rev_at_run | result | valid |
|---------|----------|------------|--------|-------|
| T1      |          |            |        | yes / stale / invalidated |

## Invalidation log
- <thời điểm> — task — lý do (write nào chạm read_set) — hành động (block/abort/re-run)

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
- [ ] Không có hai task ghi cùng `write_set` mà thiếu serialize/cách ly
- [ ] Không task nào `done` từ observation `stale`/`invalidated` chưa re-run
