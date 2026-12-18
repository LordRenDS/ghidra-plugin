---
name: ghidra-automation-scripts
description: Ghidra automation, script execution, and batch processing via MCP. Use when running Java or Python Ghidra scripts, executing inline script snippets, performing batch documentation or renaming passes, and automating program analysis.
---

# Ghidra Automation & Scripting

Automation workflows in `ghidra-plugin_ghidra` (`bridge-mcp-ghidra`): running Ghidra scripts, executing inline Java snippets, batch documentation/renaming, and managing project/analyzer lifecycles.

> [!IMPORTANT]
> **Script Execution Gate**: `run_ghidra_script` and `run_script_inline` require `GHIDRA_MCP_ALLOW_SCRIPTS=1` in the Ghidra MCP server environment (`v5.4.1+`).

---

## 1. Running Ghidra Scripts

### Discovering Scripts
- `list_scripts()` *(default `program` group)* — lists available scripts in active Ghidra script directories.

### Executing a Script by Name
```python
run_ghidra_script(
    script_name="CountFunctions.java",
    args=["--verbose"],
    capture_output=True,
    timeout_seconds=120,
)
```

### Running Dynamic Inline Scripts
`run_script_inline` executes **Java** script code in Ghidra's runtime context (`currentProgram`, `monitor`, `println`, etc.):
```python
run_script_inline(
    code="""
println("Analyzing entry points...");
for (var it = currentProgram.getSymbolTable().getExternalEntryPointIterator(); it.hasNext(); ) {
    println("Entry point: " + it.next());
}
""",
)
```

---

## 2. Batch Operations & Bulk Documentation

### Batch Comments *(requires `load_tool_group(group="comment")`)*
Sets plate, pre/eol/post disassembly, and decompiler comments on one target address/function, or applies generic `comments=[...]` across any of the five listing kinds (`comment_type`, including empty/null clearing):
```python
batch_set_comments(
    address="0x00401000",
    plate_comment="Main packet dispatcher",
    disassembly_comments=[{"address": "0x00401014", "comment": "Validate header magic"}],
    decompiler_comments=[{"address": "0x00401020", "comment": "Dispatch command ID"}],
)
# Generic multi-address mode:
batch_set_comments(
    comments=[{"address": "0x00401014", "comment": "Validate magic", "comment_type": "eol"}],
)
```

### Batch Function Component Renaming *(default `function` group)*
```python
batch_rename_function_components(
    function="0x00401000",
    function_name="DispatchPacket",
    parameter_renames={"param_1": "pPacket", "param_2": "dwLen"},
    local_renames={"uVar1": "dwPacketType", "iVar2": "nIndex"},
)
```

### Atomic Bulk Editing *(rolls back completely on any item failure)*
- **Functions** *(default `function` group)*: `rename_function(renames=[...])`, `create_function(items=[...])`
- **Symbols & Labels** *(group `symbol`)*: `rename_symbol(renames=[...], kind="class"|"namespace")`, `create_label(labels=[...], namespace="...", primary=True)`
- **Data Types & Structs** *(group `datatype`)*: `apply_data_type(items=[...], label="...")`, `add_struct_field(struct_name="...", fields=[...], overwrite=False)`

### Bulk Function Documentation *(requires `load_tool_group(group="analysis")`)*
`apply_documentation` applies signature, prototype, variable types/renames, plate comments, labels, and tags to one function or many via `entries=[...]`:
```python
apply_documentation(
    address="0x00401000",
    name="ProcessPacket",
    plate_comment="Validates and dispatches incoming protocol packets.",
    variable_types={"uVar1": "dword"},
    variable_renames={"uVar1": "dwPacketType"},
    tag_comments={},
)
```

Always call `save_program()` (or `save_all_programs()`) after batch mutations.

---

## 3. Analysis Management & Project Lifecycle

### Automated Analyzers
- Trigger auto-analysis *(requires `load_tool_group(group="analysis")`)*: `run_analysis(program="...")`
- Full re-analysis *(default `program` group)*: `reanalyze(program="...")`
- Poll background status *(default `program` group)*: `analysis_status(program="...")`
- Configure specific analyzers *(group `analysis`)*: `list_analyzers()`, `configure_analyzer(...)`

### Project & Binary Import
- Import binary into current project *(default `program` group)*:
  `import_file(file_path="C:\\targets\\sample.bin", language="ARM:LE:32:v5t", project_folder="/", auto_analyze=True)`
- Open program from current project *(default `program` group)*: `open_program(path="/sample.bin")`
- Inspect active project metadata *(requires `load_tool_group(group="project")`)*: `get_project_info()`
- Open a project file/URL *(requires `load_tool_group(group="headless")`)*: `open_project(path="C:\\ghidra_projects\\Triage.gpr")`
