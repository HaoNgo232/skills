# Bindings — capability → primitive thật

Orchestrator dò mục khớp CLI đang chạy. Không khớp → Fallback Ladder trong SKILL.md.
Mọi binding đọc/ghi state đều trỏ về `WORKFLOW_STATE.md` ở **root repo**.

## claude-code
- dispatch:               Task tool (subagent trong `.claude/agents/`)
- dispatch_parallel:      nhiều Task call trong cùng 1 message
- read_state/write_state: Read / Write trên `WORKFLOW_STATE.md` (root)
- read_inputs:            Read
- ask_user:               hội thoại trực tiếp
- quality_gate:           tự kiểm trong reasoning + slash command nếu có

## opencode
- dispatch:               task/subagent primitive của opencode (agent đã khai báo)
- dispatch_parallel:      nhiều task call song song trong 1 lượt
- read_state/write_state: đọc/ghi file `WORKFLOW_STATE.md` (root)
- read_inputs:            đọc file trong workspace
- ask_user:               hội thoại trực tiếp
- quality_gate:           tự kiểm trong reasoning

## pi
- dispatch:               <điền>
- dispatch_parallel:      <điền>
- read_state/write_state: <điền — trỏ về WORKFLOW_STATE.md root>
- read_inputs:            <điền>
- ask_user:               <điền>
- quality_gate:           <điền>

## oh my pi
- dispatch:               <điền>
- dispatch_parallel:      <điền>
- read_state/write_state: <điền — trỏ về WORKFLOW_STATE.md root>
- read_inputs:            <điền>
- ask_user:               <điền>
- quality_gate:           <điền>

## agy-cli
- dispatch:               <điền>
- dispatch_parallel:      <điền>
- read_state/write_state: <điền — trỏ về WORKFLOW_STATE.md root>
- read_inputs:            <điền>
- ask_user:               <điền>
- quality_gate:           <điền>
