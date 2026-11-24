---
name: ghidra-security-analysis
description: Binary security auditing, malware triage, and vulnerability analysis with Ghidra MCP. Use when detecting crypto constants/algorithms, identifying malware behaviors, extracting IOCs, finding anti-analysis/anti-debug techniques, and tracing suspicious API call chains.
---

# Ghidra Security Analysis & Malware Triage

Guided security audit workflow for analyzing suspicious binaries, cryptographic primitives, evasion techniques, and global state using `ghidra-plugin_ghidra` (`bridge-mcp-ghidra`).

## 0. Lazy Tool Group Prerequisites
Load the required groups before running triage tools:
- `load_tool_group(group="malware")` — `detect_crypto_constants`, `detect_malware_behaviors`, `find_anti_analysis_techniques`, `extract_iocs_with_context`, `analyze_api_call_chains`.
- `load_tool_group(group="datatype")` — `audit_global`, `audit_globals_in_function`.
- `load_tool_group(group="analysis")` — `find_dead_code`, `find_code_gaps`.

---

## 1. Initial Automated Security Triage *(group `malware`)*

1. **Detect Cryptographic Constants & Primitives**:
   - `detect_crypto_constants(program="...")` — scans for AES S-Boxes, MD5/SHA IVs, CRC polynomials, RC4/TEA/XTEA constants.
2. **Detect Malware Behaviors & Capabilities**:
   - `detect_malware_behaviors(program="...")` — identifies injection, unhooking, keylogging, persistence, and token manipulation patterns.
3. **Find Anti-Analysis & Anti-Debugging Techniques**:
   - `find_anti_analysis_techniques(program="...")` — detects debugger probing, timing checks, and VM/sandbox strings.
4. **Extract Indicators of Compromise (IOCs)**:
   - `extract_iocs_with_context(program="...")` — extracts IPs, URLs, domains, file paths, registry keys, and referencing functions.

---

## 2. Deep Dive: API Chains, Globals & Code Coverage

1. **Trace API Call Patterns** *(group `malware`)*:
   - `analyze_api_call_chains(program="...")` — surfaces suspicious API call patterns across the program.
2. **Audit Global Variables & Shadowing**:
   - Global audit *(group `datatype`)*: `audit_global(address="0x00408000")`, `audit_globals_in_function(function="0x00401000")`
   - Shadowed globals *(default `listing` group)*: `list_shadowed_globals()`
3. **Identify Unreachable Logic & Coverage Gaps** *(group `analysis`)*:
   - Unreachable code blocks: `find_dead_code(function_name="FUN_00401000")`
   - Unanalyzed executable code gaps: `find_code_gaps(min_size=16)`

---

## 3. Reporting Structure for Security Findings

```markdown
### Binary Security Audit Summary

#### 1. Threat Classification & Capability Overview
- **Observed Behaviors**: [e.g., Memory Injection, C2 Beaconing]
- **Crypto Identified**: [e.g., AES-256 S-Box @ 0x0040A100]
- **Evasion / Anti-Analysis**: [e.g., PEB BeingDebugged check @ 0x00401120]

#### 2. Extracted Indicators of Compromise (IOCs)
| Type | Value | Referencing Function | Notes |
| :--- | :--- | :--- | :--- |
| **C2 Domain** | `example-c2.com` | `fnConnectNetwork` @ `0x00402000` | Port 443 HTTPS |

#### 3. Critical API Call Chains
- `main` -> `Subroutine_401500` -> `VirtualAlloc(PAGE_EXECUTE_READWRITE)` -> `WriteProcessMemory`
```
