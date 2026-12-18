---
name: ghidra-reversing
description: Static binary reverse engineering with Ghidra MCP. Use when navigating binaries, decompiling functions, analyzing control flow, tracing call graphs, following cross-references (XREFs), refactoring variables, and documenting assembly/decompiled code.
---

# Ghidra Static Reversing & Decompilation

Structured workflows for static reverse engineering using the `ghidra-plugin_ghidra` (`bridge-mcp-ghidra`) MCP server.

## 0. Lazy Tool Group Prerequisites
`bridge-mcp-ghidra` connects in `--lazy` mode by default with only 3 dynamic groups (`listing`, `function`, `program`) plus static bridge tools (`list_instances`, `connect_instance`, `list_tool_groups`, `load_tool_group`, `unload_tool_group`, `check_tools`, `search_tools`, `import_file`). Load additional groups on demand with `load_tool_group`:
- `load_tool_group(group="xref")` — XREFs and call graphs (`get_xrefs_to`, `get_xrefs_from`, `get_function_call_graph`, `analyze_call_graph`, `get_assembly_context`, `add_memory_reference`).
- `load_tool_group(group="analysis")` — control/data flow, P-code, program partitioning, byte/instruction search (`analyze_control_flow`, `analyze_dataflow`, `get_function_pcode`, `partition_program`, `search_byte_patterns`, `search_instructions`, `apply_documentation`).
- `load_tool_group(group="decompile-tree")` — corpus-wide decompiled C file trees (`decompile_tree_create`, `decompile_tree_configure`, `decompile_tree_run`, `decompile_tree_status`, `decompile_tree_pin_module`, `decompile_tree_delete`).
- `load_tool_group(group="datatype")`, `load_tool_group(group="symbol")`, `load_tool_group(group="comment")` — global/variable typing, symbols, and listing comments.
- `load_tool_group(group="getter")` — active GUI cursor (`get_ui_cursor`).

---

## 1. Initial Program Context & Navigation

1. **Verify Active Instance & Open Program**:
   - `list_instances` / `connect_instance(project="...")` — confirm target Ghidra instance.
   - `list_open_programs` / `open_program(path="...")` / `switch_program(program="...")` — verify active target (pass `program=` explicitly when multiple programs are open).
   - `get_metadata(program="...")` — returns program name, language ID, compiler spec, image base, and memory info.
   - `get_entry_points` / `get_address_spaces` — inspect entry points and physical/overlay address spaces.
   - `get_ui_cursor()` *(group `getter`)* — inspect active cursor address, function, and selection in Ghidra UI.

2. **Locate Target Logic**:
   - Strings: `search_strings(query="...")` or `list_strings(min_length=1)` (`min_length` defaults to `4`; pass `1` for short strings or `0` for no length limit)
   - Functions: `find_functions(pattern="*Init*")` (or `query=`, `name_pattern=`, `regex=`)
   - Cached function bundles (MCP resources): `ghidra://programs` for open programs and `ghidra://function/{program}/{address}` for cached Markdown decompilation/xrefs/comments
   - Inventory (imports, exports, segments, classes, namespaces, data items, equates):
     `list_program_items(kind="imports")`, `list_program_items(kind="exports")`, `list_program_items(kind="segments")`, `list_program_items(kind="equates", name_contains="FLAG")`
   - Raw byte / instruction patterns *(group `analysis`)*:
     `search_byte_patterns(pattern="55 8b ec")`, `search_instructions(mnemonic="BLX")`

---

## 2. Function Decompilation & Flow Analysis

1. **Decompile & Disassemble**:
   - Primary decompile & metadata (supports single or bulk `functions=`):
     `get_functions(address="0x00401000")` or `get_functions(function="ProcessData", include_disasm=True)`
   - Refresh stale decompiler cache after type/flow edits: `force_decompile(address="0x00401000")`
   - Raw assembly listing: `disassemble_function(address="0x00401000")`

2. **Trace Call Relationships & Cross-References** *(group `xref`)*:
   - Incoming/outgoing references: `get_xrefs_to(address="0x00401000")`, `get_xrefs_from(address="0x00401000")`
   - Call graph traversal: `get_function_call_graph(function="0x00401000", depth=2)`, `analyze_call_graph(start_function="main", end_function="0x00401000")`, `get_full_call_graph`
   - Caller assembly context: `get_assembly_context(xref_sources="0x00401120")`
   - Bridge indirect calls / pointer tables: `add_memory_reference(from_address="0x00401500", to_address="0x00408000", ref_type="CALL")`

3. **Data Flow, Control Flow & P-Code** *(group `analysis`)*:
   - Value propagation: `analyze_dataflow(address="0x00401000", variable="r0", direction="forward")`
   - Control flow complexity: `analyze_control_flow(function_name="ProcessData")`
   - Raw P-code inspection: `get_function_pcode(function="0x00401000")`

---

## 3. Refactoring & Code Documentation Workflow

### Hungarian Naming Conventions
Apply consistent typed Hungarian prefixes when renaming globals, parameters, locals, and struct fields:

| Type / Semantics | Prefix | Examples |
| :--- | :--- | :--- |
| **DWORD / uint32** | `dw` | `dwFlags`, `dwCount`, `dwStatus` |
| **WORD / uint16** | `w` | `wPort`, `wIndex`, `wPacketId` |
| **BYTE / uint8** | `b`, `by` | `bValue`, `byOpcode`, `bState` |
| **int / signed int / short** | `n` | `nCount`, `nOffset`, `nDelta`, `nResult` |
| **char / signed int8** | `c` | `cChar`, `cVal` |
| **C-String / Wide String** | `sz`, `wsz` | `szName`, `szPath`, `wszTitle` |
| **Pointer / Reference** | `p` | `pData`, `pNext`, `pBuffer` |
| **Boolean** | `f` / `b` | `fEnabled`, `bVisible` |
| **Function Pointer** | `fn` / `pfn` | `fnCallback`, `pfnHandler` |
| **OS / System Handle** | `h` | `hModule`, `hFile`, `hThread` |
| **Buffer / Size Count** | `cb` | `cbSize`, `cbBuffer`, `cbTotal` |

### A. Function Signatures & Variables
1. **Set Function Prototype** (note: `prototype`'s name does not rename the symbol — use `rename_function` or `batch_rename_function_components` to rename):
   ```python
   set_function_prototype(
       function_address="0x00401000",
       prototype="int __cdecl ProcessData(byte* pBuffer, dword dwLength, int nFlags)",
   )
   ```
   To change only the calling convention without rebuilding the prototype or discarding custom storage:
   `set_function_calling_convention(function_address="0x00401000", calling_convention="__fastcall")`
2. **Type & Rename Variables**:
   - Retype a single variable or parameter:
     `set_variable_type(function_address="0x00401000", variable_name="uVar1", new_type="dword")`
   - Rename multiple variables:
     `rename_variables(function_address="0x00401000", variable_renames={"uVar1": "dwPacketSize", "iVar2": "nLoopIndex"})`
   - Atomic multi-variable type + rename:
     `set_variables(function="0x00401000", variables='{"uVar1": {"name": "dwPacketSize", "type": "dword"}}', program="...")`
   - Atomic function + params + locals rename:
     `batch_rename_function_components(function="0x00401000", function_name="ProcessData", parameter_renames={"param_1": "pBuffer"}, local_renames={"iVar1": "nIndex"})`

### B. Refactoring Global Symbols & Data
Prefer atomic `set_global` *(group `datatype`)*, which validates naming (`g_<Hungarian>...`) and applies type + name + plate comment in one transaction:
```python
set_global(
    address="0x00405020",
    name="g_dwGlobalStatus",
    type_name="dword",
    plate_comment="Global status bitmask: 0x1=Init, 0x2=Active, 0x4=Error",
)
```
Alternatively, step manually *(groups `datatype`, `symbol`, `comment`)*:
1. `apply_data_type(address="0x00405020", type_name="dword")`
2. `rename_symbol(target="0x00405020", new_name="g_dwGlobalStatus")` (use `kind="class"` or `kind="namespace"` to rename addressless namespaces/classes: `rename_symbol(target="OldClass", new_name="NewClass", kind="class")`)
3. `create_label(address="0x00405020", name="g_dwGlobalStatus", namespace="MyNamespace", primary=True)`
4. `set_comment(address="0x00405020", comment="Status flags: 0x1=Init, 0x2=Active", type="pre")`

5. **Persist Changes**: Always finish refactoring sessions with `save_program()` (or `save_all_programs()`).

### C. Scalar Constants (Equates) *(default `listing` group)*
Apply, rename, or remove named scalar constants (`equates`) across an instruction or function:
```python
set_equate(action="apply", name="FLAG_ACTIVE", value="0x1", function_address="0x00401000", operand_index=-1)
set_equate(action="rename", name="FLAG_ACTIVE", new_name="STATE_ACTIVE")
```
Query existing equates via `list_program_items(kind="equates", include_references=True)`.

### D. Localized Decompiler Overrides *(default `function` group)*
Fix broken call sites, stack pointers, or shifted `this`/container pointers without rewriting whole signatures:
- **Call-site prototype override**:
  `get_call_site_prototype(call_address="0x00401040")`
  `set_call_site_prototype(call_address="0x00401040", prototype="int __cdecl printf(char *fmt, int val)")`
- **Instruction stack-depth override**:
  `get_stack_depth_change(address="0x00401044")`
  `set_stack_depth_change(address="0x00401044", stack_depth_change=4)`
  `remove_stack_depth_change(address="0x00401044")`
- **Relative pointer / `ADJ()` offset** (for pointer locals/params, including implicit `this`):
  `adjust_pointer_offset(function_address="0x00401000", variable_name="pObj", base_type="MY_STRUCT", component_offset=16)`

---

## 4. Troubleshooting & Multi-Space Addressing

- **Missing / Undefined Instructions**:
  `disassemble_bytes(address="0x...", length=32)` followed by `create_function(address="0x...")` (`disassemble_bytes` does not trigger auto-analysis, so call `create_function` explicitly).
- **Wrong / Conflicting Data Units** *(group `datatype`)*:
  `clear_data(address="0x...", size=4)` undefines data without changing memory bytes (omit `size` to clear the complete containing item).
- **Broken Branch / Switch Flow**:
  `clear_flow_and_repair(address="0x...")` then `force_decompile(address="0x...")`.
- **Multi-Space / Banked / Overlay Targets**:
  When multiple blocks or overlays share numerical RAM addresses, inspect blocks with `get_address_spaces()` or `list_program_items(kind="segments")`, and qualify addresses as `<space>:<hex>` or `<overlay>::0x<hex>` across `get_functions`, `disassemble_function`, `get_xrefs_to`, and refactoring calls.

---

## 5. Corpus-Wide Decompilation Tree & Partitioning

When answering corpus-wide questions (*"which functions touch this peripheral, magic constant, or log string?"*) across hundreds or thousands of functions, materialize a searchable C file tree instead of decompiling one function at a time:

1. **Inspect Program Compartments** *(group `analysis`)*:
   `partition_program(min_size=5)` — read-only structural grouping (`qualified-name`, `mmio-page`, `literal-locality`, `address-band`) to identify library/CRT compartments worth excluding.
2. **Create, Configure & Run Tree Sweep** *(group `decompile-tree`)*:
   ```python
   decompile_tree_create(program="...", exclusions="partition:crt_stub")
   # Optional later adjustment:
   decompile_tree_configure(tree="...", exclusions="partition:crt_stub,tag:thunk")
   decompile_tree_run(tree="...", action="start")
   ```
3. **Poll & Search**:
   Poll `decompile_tree_status(tree="...")` until the sweep finishes, then Grep/Glob the reported `root` directory on disk.
4. **Refine & Clean Up**:
   Pin confirmed module boundaries with `decompile_tree_pin_module(function="0x00401000", module="net_parser")`, or deregister/delete the tree with `decompile_tree_delete(tree="...", delete_files=True)`.
