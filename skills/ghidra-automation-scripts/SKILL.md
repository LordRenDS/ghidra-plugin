---
name: ghidra-automation-scripts
description: Ghidra automation, script execution, and batch processing via MCP. Use when running Java or Python Ghidra scripts, executing inline script snippets, performing batch documentation or renaming passes, and automating program analysis.
---

# Ghidra Automation & Scripting

This skill guides automation workflows in Ghidra using MCP: running Ghidra scripts (Java/Python), executing dynamic inline snippets, and performing high-throughput batch operations across entire binaries.

---

## 1. Running Ghidra Scripts

Ghidra ships with hundreds of built-in scripts (and user-defined scripts in `ghidra_scripts/`).

### Discovering Scripts:
- `list_scripts` — lists available scripts in active script directories.

### Executing a Script by Name:
```python
# Execute a script with optional arguments
run_ghidra_script(
    script_name="CountFunctions.java",
    script_args=["--verbose"]
)
```

### Running Dynamic Inline Scripts:
For quick custom tasks that do not warrant a standalone file, execute code directly in Ghidra's runtime context:
```python
# Execute inline snippet with access to currentProgram, monitor, state
run_script_inline(
    script_code="""
println("Analyzing entry points...");
for (Address addr : currentProgram.getSymbolTable().getExternalEntryPointIterator()) {
    println("Entry point: " + addr);
}
"""
)
```

---

## 2. Batch Operations & Bulk Documentation

When refactoring or documenting large numbers of functions, use batch tools to minimize latency:

### Batch Comments:
```python
batch_set_comments(
    comments=[
        {"address": "0x00401000", "comment": "Main packet dispatcher", "type": "pre"},
        {"address": "0x00401200", "comment": "Encryption key derivation", "type": "plate"}
    ]
)
```

### Batch Function Component Renaming:
```python
batch_rename_function_components(
    operations=[
        {"function_address": "0x00401000", "variables": {"uVar1": "dwPacketType", "pVar2": "pData"}},
        {"function_address": "0x00401200", "variables": {"iVar1": "nKeyLen"}}
    ]
)
```

### Batch Program Documentation Application:
```python
batch_apply_documentation(
    documentation_payload={ ... }
)
```

---

## 3. Analysis Management & Project Lifecycle

### Triggering Automated Analyzers:
- Run all analyzers: `run_analysis`
- Force re-analysis with custom options: `reanalyze`
- Check status of background analysis: `analysis_status`

### Headless & Project Management:
- Import new binary: `import_file(file_path="C:\\targets\\sample.bin", project_name="TriageProject")`
- Open project: `open_project(project_path="C:\\ghidra_projects\\MalwareTriage.gpr")`
- Get active project metadata: `project_info`
