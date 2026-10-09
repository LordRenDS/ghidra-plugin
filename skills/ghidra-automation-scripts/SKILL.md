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

---

## 4. Nintendo DS Automation Script Templates

These battle-tested Ghidra Python/Jython automation templates can be run directly via `run_ghidra_script` or embedded via `run_script_inline` during NDS reverse engineering sessions.

### A. NDS Memory Setup (`nds_setup_memory.py`)
Configures the standard Nintendo DS ARM9 architecture memory blocks (ITCM, DTCM, Hardware I/O, External Memory Control, and BIOS) and labels primary hardware registers.

```python
# Setup Nintendo DS ARM9 Memory Map & Hardware Registers in Ghidra
# @category Nintendo DS
# @author Antigravity
# @keybinding
# @menupath Tools.NDS.Setup Memory Map
# @toolbar

from ghidra.program.model.symbol import SourceType
from ghidra.program.model.mem import MemoryConflictException

def get_or_create_block(memory, name, start_addr_val, size_bytes, r, w, x, is_volatile, comment):
    """Creates an uninitialized memory block if it does not already exist."""
    addr = toAddr(start_addr_val)
    existing = memory.getBlock(addr)
    if existing is not None:
        println("[*] Memory block already exists at 0x%08X: %s" % (start_addr_val, existing.getName()))
        return existing

    try:
        block = memory.createUninitializedBlock(name, addr, size_bytes, False)
        block.setRead(r)
        block.setWrite(w)
        block.setExecute(x)
        block.setVolatile(is_volatile)
        block.setComment(comment)
        println("[+] Created block '%s': 0x%08X - 0x%08X (%d KB)" % (
            name, start_addr_val, start_addr_val + size_bytes - 1, size_bytes // 1024
        ))
        return block
    except MemoryConflictException as e:
        printerr("[-] Memory conflict creating block '%s': %s" % (name, e.getMessage()))
        return None
    except Exception as e:
        printerr("[-] Error creating block '%s': %s" % (name, str(e)))
        return None

def add_register_label(symbol_table, addr_val, name):
    """Creates a user-defined label for a hardware I/O register."""
    addr = toAddr(addr_val)
    try:
        symbol_table.createLabel(addr, name, SourceType.USER_DEFINED)
        println("  [+] Labeled register %s at 0x%08X" % (name, addr_val))
    except Exception as e:
        printerr("  [-] Failed to label %s at 0x%08X: %s" % (name, addr_val, str(e)))

def run():
    if currentProgram is None:
        printerr("[-] No active program loaded in Ghidra!")
        return

    memory = currentProgram.getMemory()
    symbol_table = currentProgram.getSymbolTable()

    println("==================================================")
    println("  Configuring Nintendo DS (ARM9) Memory Map")
    println("==================================================")

    # 1. Create standard ARM9 memory blocks
    # ITCM: 0x01000000, 32KB (0x8000), R/W/X
    get_or_create_block(memory, "ITCM", 0x01000000, 0x8000, True, True, True, False, "Instruction Tightly-Coupled Memory (32 KB)")

    # DTCM: 0x027E0000, 16KB (0x4000), R/W
    get_or_create_block(memory, "DTCM", 0x027E0000, 0x4000, True, True, False, False, "Data Tightly-Coupled Memory (16 KB mirror)")

    # IO_REGS: 0x04000000, 64KB (0x10000), R/W, Volatile
    get_or_create_block(memory, "IO_REGS", 0x04000000, 0x10000, True, True, False, True, "Hardware I/O Registers (64 KB)")

    # IO_EXMEM: 0x04100000, 64KB (0x10000), R/W, Volatile (covers REG_EXMEMCNT at 0x04100010)
    get_or_create_block(memory, "IO_EXMEM", 0x04100000, 0x10000, True, True, False, True, "External Memory Control Registers")

    # ARM9_BIOS: 0xFFFF0000, 32KB (0x8000), R/X
    get_or_create_block(memory, "ARM9_BIOS", 0xFFFF0000, 0x8000, True, False, True, False, "ARM9 BIOS ROM (32 KB)")

    # 2. Mark critical hardware I/O registers
    println("\n[*] Labeling Hardware I/O Registers:")
    registers = [
        (0x04000000, "REG_DISPCNT"),
        (0x040001A4, "REG_ROMCTRL"),
        (0x04000210, "REG_IE"),
        (0x04000214, "REG_IF"),
        (0x04100010, "REG_EXMEMCNT"),
    ]

    for addr_val, reg_name in registers:
        add_register_label(symbol_table, addr_val, reg_name)

    println("==================================================")
    println("  NDS ARM9 Memory Configuration Complete")
    println("==================================================")

run()
```

### B. NDS Overlay Manager (`nds_overlay_manager.py`)
Parses the standard ARM9 Overlay Table (`y9.bin`) extracted from an NDS ROM and constructs proper namespaced Overlay Memory Blocks in the active Ghidra program. If overlay binary files are present in the designated directory, it loads the payload into initialized memory; otherwise, it creates uninitialized overlay placeholders.

```python
# Parse Nintendo DS ARM9 Overlay Table (y9.bin) and create Overlay Memory Blocks
# @category Nintendo DS
# @author Antigravity
# @keybinding
# @menupath Tools.NDS.Import Overlays from y9.bin
# @toolbar

import struct
import os
from ghidra.program.model.symbol import SourceType
from ghidra.program.model.mem import MemoryConflictException
from java.io import File, FileInputStream

def parse_y9(y9_path):
    """
    Parses y9.bin table entries. Each entry is 32 bytes (8 x uint32-LE):
    +0x00: Overlay ID
    +0x04: RAM Target Address
    +0x08: RAM Size
    +0x0C: BSS Size
    +0x10: SINIT Start Address
    +0x14: SINIT End Address
    +0x18: FAT File ID
    +0x1C: Flags / Compressed Size
    """
    entries = []
    with open(y9_path, "rb") as f:
        data = f.read()

    entry_size = 32
    count = len(data) // entry_size
    for i in range(count):
        chunk = data[i * entry_size:(i + 1) * entry_size]
        if len(chunk) < 32:
            break
        fields = struct.unpack("<8I", chunk)
        entries.append({
            "id": fields[0],
            "ram_address": fields[1],
            "ram_size": fields[2],
            "bss_size": fields[3],
            "sinit_init": fields[4],
            "sinit_end": fields[5],
            "file_id": fields[6],
            "flags": fields[7]
        })
    return entries

def find_overlay_binary(overlays_dir, overlay_id):
    """Finds an existing overlay binary file in the given directory."""
    if not overlays_dir or not os.path.isdir(overlays_dir):
        return None

    candidates = [
        "overlay9_%04d.bin" % overlay_id,
        "overlay_%04d.bin" % overlay_id,
        "overlay9_%d.bin" % overlay_id,
        "overlay_%d.bin" % overlay_id,
    ]
    for c in candidates:
        p = os.path.join(overlays_dir, c)
        if os.path.isfile(p):
            return p
    return None

def create_overlay_block(memory, symbol_table, entry, overlays_dir):
    """Creates a namespaced overlay memory block in Ghidra."""
    overlay_id = entry["id"]
    ram_addr = entry["ram_address"]
    ram_size = entry["ram_size"]
    bss_size = entry["bss_size"]
    total_size = ram_size + bss_size

    if ram_size == 0 and bss_size == 0:
        return

    block_name = "overlay9_%04d" % overlay_id
    base_addr = toAddr(ram_addr)

    # Check if an overlay file is available on disk
    bin_path = find_overlay_binary(overlays_dir, overlay_id)
    block = None

    try:
        if bin_path and os.path.getsize(bin_path) == ram_size:
            # Load initialized block with raw binary payload
            fis = FileInputStream(File(bin_path))
            try:
                block = memory.createInitializedBlock(
                    block_name, base_addr, fis, ram_size, monitor, True
                )
                block.setRead(True)
                block.setWrite(True)
                block.setExecute(True)
                block.setComment("NDS Overlay %d (File: %s)" % (overlay_id, os.path.basename(bin_path)))
                println("[+] Created initialized overlay '%s' at 0x%08X (size: 0x%X)" % (
                    block_name, ram_addr, ram_size
                ))
            finally:
                fis.close()

            # Append BSS block if present
            if bss_size > 0:
                bss_name = "%s_bss" % block_name
                bss_addr = toAddr(ram_addr + ram_size)
                bss_block = memory.createUninitializedBlock(
                    bss_name, bss_addr, bss_size, True
                )
                bss_block.setRead(True)
                bss_block.setWrite(True)
                bss_block.setExecute(False)
                bss_block.setComment("NDS Overlay %d BSS" % overlay_id)
        else:
            # Create uninitialized overlay block
            block = memory.createUninitializedBlock(
                block_name, base_addr, total_size, True
            )
            block.setRead(True)
            block.setWrite(True)
            block.setExecute(True)
            block.setComment("NDS Overlay %d (RAM: 0x%X, BSS: 0x%X)" % (overlay_id, ram_size, bss_size))
            println("[+] Created uninitialized overlay '%s' at 0x%08X (total: 0x%X)" % (
                block_name, ram_addr, total_size
            ))

        # Label SINIT (static initializer) routine if present
        if block is not None and entry["sinit_init"] != 0:
            sinit_val = entry["sinit_init"]
            if ram_addr <= sinit_val < ram_addr + total_size:
                offset_in_block = sinit_val - ram_addr
                sinit_addr = block.getStart().add(offset_in_block)
                symbol_table.createLabel(sinit_addr, "%s_sinit" % block_name, SourceType.USER_DEFINED)
                println("    [+] Labeled static initializer: %s_sinit at 0x%08X" % (block_name, sinit_val))

    except MemoryConflictException as e:
        printerr("[-] Conflict creating overlay '%s': %s" % (block_name, e.getMessage()))
    except Exception as e:
        printerr("[-] Error creating overlay '%s': %s" % (block_name, str(e)))

def run():
    if currentProgram is None:
        printerr("[-] No active program loaded in Ghidra!")
        return

    # Determine input files (via script arguments or interactive prompt)
    args = getScriptArgs()
    y9_path = None
    overlays_dir = None

    if len(args) >= 1:
        y9_path = args[0]
        if len(args) >= 2:
            overlays_dir = args[1]
    elif not isRunningHeadless():
        y9_file = askFile("Select NDS ARM9 Overlay Table (y9.bin)", "Open")
        if y9_file:
            y9_path = y9_file.getAbsolutePath()
            try:
                ov_dir = askDirectory("Select Overlays Directory (Cancel to skip payload loading)", "Select")
                if ov_dir:
                    overlays_dir = ov_dir.getAbsolutePath()
            except Exception:
                overlays_dir = None

    if not y9_path or not os.path.isfile(y9_path):
        printerr("[-] Valid y9.bin path must be provided.")
        return

    println("==================================================")
    println("  Parsing NDS ARM9 Overlay Table: " + y9_path)
    println("==================================================")

    entries = parse_y9(y9_path)
    println("[*] Found %d overlay entries in y9.bin" % len(entries))

    memory = currentProgram.getMemory()
    symbol_table = currentProgram.getSymbolTable()

    success_count = 0
    for entry in entries:
        create_overlay_block(memory, symbol_table, entry, overlays_dir)
        success_count += 1

    println("==================================================")
    println("  Successfully processed %d overlay definitions" % success_count)
    println("==================================================")

run()
```

