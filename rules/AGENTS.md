# Ghidra Reverse Engineering & Tool Guidelines

Follow these invariants whenever analyzing binaries with the `ghidra-plugin_ghidra` MCP server (`bridge-mcp-ghidra`).

## 1. Core Principles & Session Setup
- **Evidence First**: Base all architectural, algorithmic, and semantic conclusions on verified disassembly, decompiled code (`get_functions`), memory (`read_memory`), and cross-references.
- **Instance & Program Context**: Verify the target instance with `list_instances` / `connect_instance`, check open programs via `list_open_programs` (or `list_project_files` + `open_program`), and inspect `get_metadata`. When more than one program is open, pass `program=` explicitly on subsequent tool calls.
- **Mandatory Persistence**: After static refactoring (renames, prototypes, types, comments, structs), persist changes with `save_program` (or `save_all_programs`). Unsaved mutations stay in an uncommitted state and are lost on close.

## 2. Lazy Tool Groups (`--lazy` Bridge Mode)
- By default (`--lazy`), `bridge-mcp-ghidra` loads only 3 dynamic core groups (`listing`, `function`, `program`) plus static bridge tools (`list_instances`, `connect_instance`, `list_tool_groups`, `load_tool_group`, `unload_tool_group`, `check_tools`, `search_tools`, `import_file`).
- Before calling tools outside the defaults, call `list_tool_groups` and `load_tool_group(group="<name>")`:
  - `xref`, `datatype`, `symbol`, `comment`, `analysis`, `decompile-tree`, `emulation`, `debugger`, `malware`, `project`, `headless`, `getter`, `utility`.
- Use `search_tools(query="...")` or `check_tools(tools=[...])` when unsure of a tool name or availability.
- **MCP Resources**: Read `ghidra://programs` and `ghidra://function/{program}/{address}` for cached Markdown function bundles (invalidated automatically on writes).

## 3. Skill Routing & Detailed Workflows
Delegate detailed procedures, naming tables, and verified recipes to the bundled skills:
- **`ghidra-reversing`**: Static navigation, `get_functions` / `force_decompile`, `decompile-tree`, XREFs, equates, Hungarian naming, `set_global`, flow repair, `<space>:<hex>` addressing, and localized decompiler overrides (`set_stack_depth_change`, `set_call_site_prototype`, `set_function_calling_convention`, `adjust_pointer_offset`).
- **`ghidra-types-and-structs`**: Struct/enum/union recovery (`create_struct`, `create_derived_type`, `find_type_users`, `get_struct_layout`), bulk `add_struct_field`, struct descriptions (`set_comment(type="struct", ...)`), `clear_data`, and variable typing.
- **`ghidra-automation-scripts`**: Ghidra scripts (`run_ghidra_script`, `run_script_inline` gated by `GHIDRA_MCP_ALLOW_SCRIPTS=1`), atomic bulk editing (`rename_function`, `create_function`, `rename_symbol`, `apply_data_type`, `batch_set_comments`), and project/analyzer lifecycle.
- **`ghidra-emulation-debugging`**: P-code `emulate_function` / `emulate_hash_batch` and Trace RMI `debugger_*` workflows.
- **`ghidra-security-analysis`**: Crypto detection, malware behaviors, anti-analysis checks, dead code/gaps, and global audits.
