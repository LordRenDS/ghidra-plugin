# Ghidra Reverse Engineering & Tool Guidelines

Follow these invariants whenever analyzing binaries with the `ghidra-plugin_ghidra` MCP server (`bridge-mcp-ghidra`).

## 1. Core Principles & Session Setup
- **Evidence First**: Base all architectural, algorithmic, and semantic conclusions on verified disassembly, decompiled code (`get_functions`), memory (`read_memory`), and cross-references.
- **Instance & Program Context**: Verify the target instance with `list_instances` / `connect_instance`, check open programs via `list_open_programs` (or `list_project_files` + `open_program`), and inspect `get_metadata`. When more than one program is open, pass `program=` explicitly on subsequent tool calls.
- **Mandatory Persistence**: After static refactoring (renames, prototypes, types, comments, structs), persist changes with `save_program` (or `save_all_programs`). Unsaved mutations stay in an uncommitted state and are lost on close.

## 2. Lazy Tool Groups (`--lazy` Bridge Mode)
- By default, `bridge-mcp-ghidra` loads only 4 core groups (`meta`, `function`, `listing`, `program`).
- Before calling tools outside the defaults, call `list_tool_groups` and `load_tool_group(group="<name>")` for the required domain:
  - `xref`, `datatype`, `symbol`, `comment`, `analysis`, `emulation`, `debugger`, `malware`, `project`, `headless`, `getter`, `utility`.
- Use `search_tools(query="...")` or `check_tools(tools=[...])` when unsure of a tool name or availability.

## 3. Skill Routing & Detailed Workflows
Delegate detailed procedures, naming tables, and verified parameter recipes to the bundled skills:
- **`ghidra-reversing`**: Static navigation, `get_functions` / `force_decompile`, XREFs, call graphs, Hungarian naming, atomic `set_global`, flow repair, and multi-space `<space>:<hex>` addressing.
- **`ghidra-types-and-structs`**: Struct/enum/union reconstruction (`create_struct`, `create_derived_type`, `get_struct_layout`) and decompiler variable typing.
- **`ghidra-automation-scripts`**: Ghidra scripts (`run_ghidra_script`, `run_script_inline` gated by `GHIDRA_MCP_ALLOW_SCRIPTS=1`), batch operations, and project/analyzer lifecycle.
- **`ghidra-emulation-debugging`**: P-code `emulate_function` / `emulate_hash_batch` and Trace RMI `debugger_*` workflows.
- **`ghidra-security-analysis`**: Crypto detection, malware behaviors, anti-analysis checks, dead code/gaps, and global audits.
