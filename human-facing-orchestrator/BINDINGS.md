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
- isolate_workspace:      <điền — worktree/container/clone nếu có, không thì để trống>
- exclusive_lock:         <điền — file lock / process lock nếu có, không thì để trống>
- rev_query:              <điền — git rev-parse / git status --porcelain / mtime set>

## opencode
- dispatch:               task/subagent primitive của opencode (agent đã khai báo)
- dispatch_parallel:      nhiều task call song song trong 1 lượt
- read_state/write_state: đọc/ghi file `WORKFLOW_STATE.md` (root)
- read_inputs:            đọc file trong workspace
- ask_user:               hội thoại trực tiếp
- quality_gate:           tự kiểm trong reasoning
- isolate_workspace:      <điền — worktree/container/clone nếu có, không thì để trống>
- exclusive_lock:         <điền — file lock / process lock nếu có, không thì để trống>
- rev_query:              <điền — git rev-parse / git status --porcelain / mtime set>

## pi
- dispatch:               <điền>
- dispatch_parallel:      <điền>
- read_state/write_state: <điền — trỏ về WORKFLOW_STATE.md root>
- read_inputs:            <điền>
- ask_user:               <điền>
- quality_gate:           <điền>
- isolate_workspace:      <điền — worktree/container/clone nếu có, không thì để trống>
- exclusive_lock:         <điền — file lock / process lock nếu có, không thì để trống>
- rev_query:              <điền — git rev-parse / git status --porcelain / mtime set>

## oh my pi
- dispatch:               <điền>
- dispatch_parallel:      <điền>
- read_state/write_state: <điền — trỏ về WORKFLOW_STATE.md root>
- read_inputs:            <điền>
- ask_user:               <điền>
- quality_gate:           <điền>
- isolate_workspace:      <điền — worktree/container/clone nếu có, không thì để trống>
- exclusive_lock:         <điền — file lock / process lock nếu có, không thì để trống>
- rev_query:              <điền — git rev-parse / git status --porcelain / mtime set>

## agy-cli
- dispatch:               <điền>
- dispatch_parallel:      <điền>
- read_state/write_state: <điền — trỏ về WORKFLOW_STATE.md root>
- read_inputs:            <điền>
- ask_user:               <điền>
- quality_gate:           <điền>
- isolate_workspace:      <điền — worktree/container/clone nếu có, không thì để trống>
- exclusive_lock:         <điền — file lock / process lock nếu có, không thì để trống>
- rev_query:              <điền — git rev-parse / git status --porcelain / mtime set>

## Fallback cho verify
Orchestrator chọn mức bảo vệ VW theo thứ tự:
1. có `isolate_workspace`  → dùng (M1)
2. else có `exclusive_lock` → dùng (M2)
3. else có `rev_query`      → dùng (M3)
4. else                     → cấm kết luận từ verify, báo người dùng
