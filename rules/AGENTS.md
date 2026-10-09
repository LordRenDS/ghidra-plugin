# Ghidra Reverse Engineering & Tool Guidelines

When working with binaries, disassembly, decompilation, and reverse engineering tasks using the Ghidra MCP server, you must adhere to the following rules and operational patterns.

---

## 1. Core Principles & Safety

- **Evidence First**: Base all architectural, algorithmic, and semantic conclusions on verified disassembly, decompiled C code, memory layouts, and cross-references (XREFs).
- **Session Verification**: Always ensure an active program is loaded and accessible before executing deep analysis chains. Use `get_current_program_info` or `check_connection` to confirm state.
- **Non-Destructive Workflow**: Avoid destructive resets or unguided overwrites. Test data type applications and structure adjustments incrementally.
- **Mandatory State Persistence (`save_program`)**: When performing static refactoring, applying data types, renaming symbols, or modifying structs via Ghidra MCP, always persist changes by calling `save_program()` (or `save_all_programs()`). Omitting this step causes modifications to remain in an uncommitted transaction state that is lost when the Ghidra session, process, or project closes.

---

## 2. Naming Conventions (Hungarian Notation)

Always apply standard typed Hungarian prefixes when renaming symbols, global variables, function arguments, and struct fields:

| Type / Semantics | Prefix | Examples |
| :--- | :--- | :--- |
| **DWORD / uint32** | `dw` | `dwFlags`, `dwCount`, `dwUnitId`, `dwStatus` |
| **WORD / uint16** | `w` | `wPort`, `wIndex`, `wX`, `wY`, `wPacketId` |
| **BYTE / uint8** | `b`, `by` | `bValue`, `byOpcode`, `bState` |
| **int / signed int** | `n` | `nCount`, `nOffset`, `nDelta`, `nResult` |
| **short / signed int16** | `n` | `nVal`, `nStep` |
| **char / signed int8** | `c` | `cChar`, `cVal` |
| **C-String (ASCII/ANSI char[])** | `sz` | `szName`, `szPath`, `szErrorMsg` |
| **Wide String (wchar_t[])** | `wsz`, `w` | `wszTitle`, `wszDescription` |
| **Pointer / Reference** | `p` | `pData`, `pNext`, `pUnit`, `pBuffer` |
| **Boolean** | `f` / `b` | `fEnabled`, `fIsActive`, `bVisible` |
| **Function Pointer** | `fn` / `pfn` | `fnCallback`, `pfnHandler`, `fnDispatch` |
| **OS / System Handle** | `h` | `hModule`, `hFile`, `hProcess`, `hThread` |
| **Buffer / Size Count** | `cb` | `cbSize`, `cbBuffer`, `cbTotal` |

---

## 3. Reliable 3-Step Data Typing Pattern

To avoid type-definition parser issues or formatting retries, always use the atomic three-step sequence for applying types and documenting symbols:

```text
Step 1: apply_data_type(address, type_name)
Step 2: rename_symbol(address, hungarian_name)
Step 3: set_comment(address, documentation, type='pre')
```

### Supported Primitive & Composite Type Names
- **Primitives**: `"dword"`, `"word"`, `"byte"`, `"int"`, `"short"`, `"char"`, `"float"`, `"double"`, `"qword"`, `"longlong"`, `"bool"`, `"pointer"`
- **Arrays**: `"char[N]"`, `"byte[N]"`, `"word[N]"`, `"dword[N]"`, `"pointer[N]"`
- **User Types**: Custom struct or enum names (e.g., `"PLAYER_DATA"`, `"GAME_STATE"`, `"PLAYER_DATA*"`)

---

## 4. Function Prototyping & Variable Renaming

- **Signature Definition**: Use `set_function_prototype(address, prototype)` with valid C syntax and calling conventions (e.g., `int __stdcall ProcessPacket(void* pPacket, uint32 dwLength)`).
- **Local Variables & Arguments**: Use `rename_variables(function_address, variable_map)` and `set_variable_type(function_address, variable_name, data_type)`.
- **Function Documentation**: Document purpose, parameters, return values, and side-effects using `set_comment` or `apply_function_documentation`.

---

## 5. Struct & Type Engineering

- **Creation & Layout**:
  1. Create container: `create_struct(name, size)` or `create_enum(name, size)`.
  2. Add fields at exact offsets: `add_struct_field(struct_name, field_name, data_type, offset)`.
  3. Validate layout & alignment: `get_struct_layout(struct_name)`.
- **Nested Types**: Use `embed_struct_field` or `create_pointer_type` for nested structures and linked references.

---

## 6. Flow Repair & Disassembly Diagnostics

- If Ghidra encounters unanalyzed bytes or control flow anomalies:
  - Disassemble bytes with `disassemble_bytes(address, length)`.
  - Fix branch targets or clear invalid instructions with `clear_flow_and_repair(address)`.
  - Force decompiler re-evaluation with `force_decompile(address)`.

---

## 7. Dynamic & Security Analysis Safeguards

- When analyzing unknown binaries or malware samples:
  - Run static triage first: `detect_crypto_constants`, `detect_malware_behaviors`, `find_anti_analysis_techniques`, `extract_iocs_with_context`.
  - Use P-code emulation (`emulate_function`) to safely simulate unpacking, hash routines, or decryption loops without host execution.

---

## 8. Embedded ARM & Nintendo DS Conventions

When working with ARM9 binaries, Nintendo DS firmware, and retail game modules:

- **Calling Convention (AAPCS)**:
  - **Parameter Passing**: Registers `r0`–`r3` pass the first four 32-bit arguments (or 64-bit split across pairs). Additional arguments are passed on the stack.
  - **Return Values**: `r0` holds 32-bit return values (or `r0`–`r1` for 64-bit integers/pointers).
  - **Link Register**: `r14` (`lr`) holds the return address.
  - **Preserved Registers**: `r4`–`r11` are callee-saved (must be preserved across calls).
  - **Scratch Register**: `r12` (`ip`) is the intra-procedure-call scratch register.
  - **Stack Alignment**: `r13` (`sp`) must maintain strict 8-byte (double-word) alignment at public function boundaries.
- **Nintendo DS Memory Map (ARM9)**:
  - `0x01000000`–`0x01007FFF`: **ITCM** (Instruction Tightly-Coupled Memory, 32 KB, R/W/X).
  - `0x02000000`–`0x023FFFFF`: **Main RAM** (4 MB, R/W/X; extended up to `0x027FFFFF` / 8 MB in DSi/developer mode).
  - `0x027E0000`–`0x027E3FFF`: **DTCM** (Data Tightly-Coupled Memory, 16 KB default mirror, R/W).
  - `0x04000000`–`0x0400FFFF`: **Hardware I/O Registers** (64 KB, volatile R/W).
  - `0xFFFF0000`–`0xFFFF7FFF`: **ARM9 BIOS ROM** (32 KB, R/X).
- **Cartridge & Anti-Piracy Hardware Registers**:
  - `0x040001A4` (`REG_ROMCTRL`): Game Cartridge ROM Bus Control Register (critical anti-tampering and encrypted card read verification).
  - `0x04100010` (`REG_EXMEMCNT`): External Memory Control Register (controls cartridge bus access timings and ARM7/ARM9 bus arbitration).
- **Overlay Address Namespacing**:
  - When analyzing binaries with overlay memory blocks (e.g. Nintendo DS `overlay9_XXXX`), memory addresses in overlays share the same numerical RAM address space as other overlays or base RAM. In Ghidra MCP, always reference overlay symbols using namespaced addresses (`<overlay_name>::<address>`, e.g., `overlay9_0000::0x02100000`) or verify the active overlay block before decompiling.


