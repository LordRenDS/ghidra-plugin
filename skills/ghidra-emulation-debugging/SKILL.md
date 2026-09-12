---
name: ghidra-emulation-debugging
description: Dynamic analysis, P-code emulation, and Ghidra Debugger control via MCP. Use when simulating function execution with P-code emulator, testing decryption/hash routines, setting breakpoints, stepping through execution, and inspecting registers and memory in the debugger.
---

# Ghidra Emulation & Dynamic Debugging

This skill covers dynamic analysis techniques using Ghidra MCP: safe P-code emulation for simulating isolated routines and full interactive debugging via Ghidra Debugger (TraceRmi).

---

## 1. P-Code Function Emulation

Ghidra's P-code emulator allows executing instructions in an isolated virtual machine without running the binary natively on the host system.

### Simulating a Function / Routine:
Use `emulate_function` to provide input arguments, registers, or initial memory state:
```python
# Emulate a decryption or hashing function
emulate_function(
    address="0x00401200",
    arguments=[0x1000, 32],      # Pointers or scalar argument values
    max_instructions=10000,       # Safety execution limit
    initial_memory={"0x1000": "41424344"} # Hex-encoded byte buffer
)
```
- **Returns**: Register state on exit (`EAX`/`RAX` return values), modified memory blocks, and instruction count executed.

### Batch Hash / Key Emulation:
- `emulate_hash_batch(address="0x00401500", inputs=["admin", "root", "guest"])` — rapidly computes and compares hash outputs for multiple test inputs.

---

## 2. Ghidra Debugger / TraceRmi Workflow

When connected to a live debug target via Ghidra Debugger:

### Step 1: Session Management
- Launch process: `debugger_launch(target_path="C:\\path\\to\\binary.exe", args=["--debug"])`
- Attach to PID: `debugger_attach(pid=1234)`
- Check status: `debugger_status`
- Detach / Stop: `debugger_detach`

### Step 2: Breakpoints & Execution Control
- Set Breakpoint: `debugger_set_breakpoint(address="0x00401050")`
- List Breakpoints: `debugger_list_breakpoints`
- Resume / Continue: `debugger_continue`
- Step Into (Single instruction/call): `debugger_step_into`
- Step Over: `debugger_step_over`
- Step Out (Until return): `debugger_step_out`

### Step 3: Inspecting Execution State
- Read CPU Registers: `debugger_registers` (returns `RAX`, `RBX`, `RIP`, `RFLAGS`, etc.)
- Read Memory Buffer: `debugger_read_memory(address="0x00500000", length=64)`
- View Call Stack / Backtrace: `debugger_stack_trace`
- Read Function Arguments: `debugger_read_args(address="0x00401050")`

### Step 4: Tracing & Memory Watching
- Trace function execution: `debugger_trace_function(address="0x00401050", max_steps=500)`
- Watch memory range for changes: `debugger_watch_memory(address="0x00500000", length=16)`
- Read trace execution log: `debugger_trace_log`
