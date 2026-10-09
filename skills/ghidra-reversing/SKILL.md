---
name: ghidra-reversing
description: Static binary reverse engineering with Ghidra MCP. Use when navigating binaries, decompiling functions, analyzing control flow, tracing call graphs, following cross-references (XREFs), refactoring variables, and documenting assembly/decompiled code.
---

# Ghidra Static Reversing & Decompilation

This skill guides static reverse engineering workflows using Ghidra MCP tools. Follow these structured workflows for systematic binary investigation, decompilation, and code comprehension.

---

## 1. Initial Program Context & Navigation

Before diving into specific functions, establish the binary context:

1. **Verify Loaded Program**:
   - `get_current_program_info` — returns program name, language ID, compiler spec, image base, and memory map.
   - `get_entry_points` — retrieves binary entry points and exported routines.
   - `get_current_address` / `get_current_function` — checks active cursor position in Ghidra UI.

2. **Locate Target Logic**:
   - Search strings: `search_strings(query="...", case_sensitive=False)` or `list_strings`
   - Search functions: `search_functions(pattern="*Init*")` or `list_functions`
   - Search imports/exports: `list_imports`, `list_exports`
   - Search raw byte patterns: `search_byte_patterns(pattern="55 8b ec ...")`

---

## 2. Function Decompilation & Flow Analysis

### Step-by-Step Function Investigation:

1. **Decompile Function**:
   - Primary: `decompile_function(address="0x00401000")`
   - If decompiler cache is stale or flow was updated: `force_decompile(address="0x00401000")`
   - For raw assembly & instruction context: `disassemble_function(address="0x00401000")` or `get_assembly_context(address="0x00401000")`

2. **Trace Call Relationships & Cross-References**:
   - Identify who calls this function: `get_function_callers(address="0x00401000")`
   - Identify what this function calls: `get_function_callees(address="0x00401000")`
   - Generate full call graph: `get_function_call_graph(address="0x00401000", depth=2)`
   - Follow data/code references: `get_function_xrefs(address="0x00401000")`, `get_xrefs_to(address="0x00401000")`, `get_xrefs_from(address="0x00401000")`

3. **Data Flow & Control Flow**:
   - Trace register/variable flow: `analyze_dataflow(address="0x00401000")`
   - Control flow graph blocks: `analyze_control_flow(address="0x00401000")`
   - Trace API call chains: `analyze_api_call_chains(address="0x00401000")`

---

## 3. Refactoring & Code Documentation Workflow

Once the purpose of a function or global is understood, document and refactor it in Ghidra:

### A. Refactoring Function Signatures & Variables
1. **Set Function Prototype**:
   ```python
   # Define calling convention, return type, function name, and typed arguments
   set_function_prototype(address="0x00401000", prototype="int __cdecl ProcessData(BYTE* pBuffer, DWORD dwLength, int nFlags)")
   ```
2. **Rename Local Variables**:
   ```python
   # Use rename_variables with Hungarian prefixes
   rename_variables(function_address="0x00401000", variables={"uVar1": "dwPacketSize", "iVar2": "nLoopIndex"})
   ```
3. **Set Variable Types**:
   ```python
   set_variable_type(function_address="0x00401000", variable_name="dwPacketSize", data_type="dword")
   ```

### B. Refactoring Global Symbols & Data
Use the atomic 3-step pattern:
1. `apply_data_type(address="0x00405020", type_name="dword")`
2. `rename_symbol(address="0x00405020", new_name="g_dwGlobalStatus")`
3. `set_comment(address="0x00405020", comment="Status flags: 0x1=Init, 0x2=Active, 0x4=Error", type="pre")`

---

## 4. Troubleshooting Disassembly & Decompilation

- **Missing / Undefined Instructions**:
  If bytes are not recognized as code, run `disassemble_bytes(address="0x...", length=32)` followed by `create_function(address="0x...")`.
- **Bad Branching / Switch Table Flow**:
  Use `clear_flow_and_repair(address="0x...")` to clear broken instruction flows and recalculate control flow.
- **P-Code Inspection**:
  If decompiler output looks ambiguous, inspect raw P-code micro-operations via `get_function_pcode(address="0x...")`.

---

## 5. Embedded ARM & NDS Reverse Engineering

When analyzing Nintendo DS binaries (`arm9.bin`, overlays, and firmware modules) in Ghidra:

### A. Raw Binary Import Rules
- **Language Selection**: Choose `ARM:LE:32:v5t` (ARMv5TE Little-Endian, ARM946E-S processor core with 32-bit words).
- **Base Address**: Set Image Base to `0x02000000` (ARM9 Main RAM load address).
- **BLZ Decompression Pre-Check**:
  - Many retail NDS ROMs (e.g., Chrono Trigger DS) apply backward LZ (BLZ/LZSS) compression to the tail of `arm9.bin`.
  - **CRITICAL**: Always decompress `arm9.bin` into `arm9_dec.bin` (using `blz -d` or `ndspy`) BEFORE importing into Ghidra! Importing a compressed binary leads to incomplete analysis, mangled pointers, and broken cross-references.

### B. ARM / Thumb Context Switching via TMode
- NDS code frequently switches between 32-bit ARM and 16-bit Thumb state (`BX` / `BLX` instructions).
- Ghidra maintains mode state using the **`TMode`** context register:
  - `TMode = 0`: 32-bit ARM mode (standard).
  - `TMode = 1`: 16-bit Thumb mode.
- If Ghidra disassembles Thumb code as invalid or illegal ARM instructions:
  1. Select the code range or function body.
  2. Right click -> `Set Register Values...` (or use script).
  3. Set register `TMode` to `1`.
  4. Clear existing instructions (`C` key) and disassemble (`D` key).

### C. Function Signatures & AAPCS Compliance
- Apply function signatures respecting the ARM Architecture Procedure Call Standard (AAPCS):
  - Parameters passed in `r0`–`r3`, return values in `r0` (or `r0`/`r1` for 64-bit).
  - Example: `int ProcessItem(void* pContext, uint32 dwItemId, uint16 wCount);`
- Always verify stack frame offsets are 8-byte aligned if standard library or float/double operations are involved.

### D. Working with Overlays via MCP
Nintendo DS games utilize dynamic overlays (`overlay9_XXXX`) loaded into RAM on demand (e.g., swapping combat logic, minigames, or menu systems into regions like `0x02100000`–`0x023FFFFF`). Multiple overlays frequently share identical RAM load addresses.

1. **Overlay Address Namespacing**:
   - Because multiple overlays can occupy the same numerical address space, Ghidra segregates them into Overlay Memory Blocks.
   - When calling Ghidra MCP tools (`decompile_function`, `disassemble_function`, `get_function_xrefs`, `set_function_prototype`), always address symbols within an overlay using the namespaced format:
     ```python
     # Address format: <overlay_block_name>::<ram_address>
     decompile_function(address="overlay9_0000::0x02100000")
     ```
   - Use `list_segments` to inspect all memory blocks and confirm the exact name of the overlay block before querying addresses.

2. **Cross-References Between `arm9.bin` and Overlays**:
   - **Main to Overlay (Loading & Invocations)**:
     - The main binary loads overlays dynamically via the SDK overlay manager (typically `FS_LoadOverlay(FS_OVERLAY_ARM9, overlayId)`). Search for overlay IDs or references to the overlay table (`y9.bin`) to trace when and where an overlay is initialized.
     - Function pointers or jump tables initialized during overlay startup link `arm9.bin` calls into overlay memory.
   - **Overlay to Main (SDK & Engine Callbacks)**:
     - Overlay code frequently invokes engine routines and hardware helpers residing in `arm9.bin` (`0x02000000`–`0x020XXXXX`).
     - Query outgoing cross-references from the overlay routine:
       ```python
       get_xrefs_from(address="overlay9_0000::0x021014a0")
       ```
     - Query incoming references into main engine routines to detect overlay consumers:
       ```python
       get_xrefs_to(address="0x02018a40")
       ```
   - **Bridging Unresolved XREFs**:
     - If indirect calls or jump tables across overlay boundaries are not resolved automatically by Ghidra's analyzer, add an explicit reference:
       ```python
       add_memory_reference(from_address="overlay9_0000::0x02101500", to_address="0x02018a40", ref_type="CALL")
       ```


