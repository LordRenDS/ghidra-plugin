---
name: ghidra-emulation-debugging
description: Dynamic analysis, P-code emulation, and Ghidra Debugger control via MCP. Use when simulating function execution with P-code emulator, testing decryption/hash routines, setting breakpoints, stepping through execution, and inspecting registers and memory in the debugger.
---

# Ghidra Emulation & Dynamic Debugging

Dynamic analysis techniques in `ghidra-plugin_ghidra` (`bridge-mcp-ghidra`): isolated P-code emulation and live debugging via Ghidra's Trace RMI Debugger.

## 0. Lazy Tool Group Prerequisites
Neither emulation nor debugger tools are loaded by default:
- `load_tool_group(group="emulation")` — loads `emulate_function` and `emulate_hash_batch`.
- `load_tool_group(group="debugger")` — loads the 16 Trace RMI `debugger_*` tools (requires CodeBrowser with the Debugger view available).

---

## 1. P-Code Function Emulation *(group `emulation`)*

Ghidra's P-code emulator simulates instructions in an isolated VM without native execution on the host.

### Simulating a Function
```python
emulate_function(
    function="0x00401200",
    registers={"R0": "0x1000", "R1": "4"},
    memory={"0x1000": "41424344"},
    max_steps=10000,
    return_registers=["R0"],
    read_memory_after={"0x1000": 4},
)
```
Returns final register state, optional post-execution memory reads, and executed instruction count.

### Batch API Hash Resolution
```python
emulate_hash_batch(
    hash_function_address="0x00401500",
    string_register="RCX",
    result_register="RAX",
    target_hash="0x6A4ABC5B",
    candidates=["VirtualAlloc", "LoadLibraryA", "GetProcAddress"],
)
```

---

## 2. Ghidra Trace RMI Debugger Workflow *(group `debugger`)*

### Step 1: Launch & Trace Discovery
- Inspect launch/attach methods for current program: `debugger_launch_offers()`
- Launch executable under Trace RMI:
  `debugger_launch(executable_path="C:\\path\\to\\binary.exe", args=["--debug"])`
- Inspect status and open traces: `debugger_status()`, `debugger_traces()`, `debugger_modules()`

### Step 2: Breakpoints & Execution Control
- Set software execution breakpoint: `debugger_set_breakpoint(address="0x00401050")`
- List breakpoints: `debugger_list_breakpoints()`
- Remove breakpoint: `debugger_remove_breakpoint(address="0x00401050")`
- Resume / interrupt: `debugger_resume()`, `debugger_interrupt()`
- Single-step (`kind` = `"into"` | `"over"` | `"out"`):
  `debugger_step(kind="into")`, `debugger_step(kind="over")`, `debugger_step(kind="out")`

### Step 3: Inspecting State & Translating Addresses
- Read CPU registers: `debugger_registers()`
- Read process memory: `debugger_read_memory(address="0x00500000", size=64)`
- Call stack backtrace: `debugger_stack_trace(depth=20)`
- Translate static ↔ runtime addresses:
  `debugger_static_to_dynamic(address="0x00401050")` / `debugger_dynamic_to_static(address="0x7FF612341050")`
