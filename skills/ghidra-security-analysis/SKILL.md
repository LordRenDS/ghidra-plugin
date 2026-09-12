---
name: ghidra-security-analysis
description: Binary security auditing, malware triage, and vulnerability analysis with Ghidra MCP. Use when detecting crypto constants/algorithms, identifying malware behaviors, extracting IOCs, finding anti-analysis/anti-debug techniques, and tracing suspicious API call chains.
---

# Ghidra Security Analysis & Malware Triage

This skill provides an automated and guided security audit workflow for analyzing suspicious binaries, identifying cryptographic routines, uncovering evasion techniques, and extracting threat intelligence (IOCs).

---

## 1. Initial Automated Security Triage

Execute static signature and pattern scanners to get an immediate overview of capabilities:

1. **Detect Cryptographic Constants & Primitives**:
   - `detect_crypto_constants` — scans memory and code for standard constants (AES S-Boxes, MD5/SHA initialization vectors, CRC polynomials, RC4 keys, TEA/XTEA constants).

2. **Detect Malware Behaviors & Capabilities**:
   - `detect_malware_behaviors` — identifies characteristic behavioral patterns such as process injection, API unhooking, keylogging patterns, persistence mechanisms, and token manipulation.

3. **Find Anti-Analysis & Anti-Debugging Techniques**:
   - `find_anti_analysis_techniques` — detects `IsDebuggerPresent`, PEB probing (`BeingDebugged`), `CheckRemoteDebuggerPresent`, timing checks (`RDTSC`), hardware breakpoint inspection (`GetThreadContext`), and sandbox / VM detection strings.

4. **Extract Indicators of Compromise (IOCs)**:
   - `extract_iocs_with_context` — extracts IPv4/IPv6 addresses, URLs, domain names, file paths, registry keys, and cryptocurrency wallet patterns along with referencing function addresses.

---

## 2. Deep Dive: API Call Chain & Dangerous Pattern Tracing

After initial triage, trace how suspicious APIs are reached and parameterized:

1. **Analyze API Call Chains**:
   - `analyze_api_call_chains(target_api="VirtualAllocEx")` or `analyze_api_call_chains(target_api="CreateRemoteThread")`
   - Maps complete execution paths from entry points down to sensitive system APIs.

2. **Audit Dangerous Memory & Pointer Handling**:
   - Audit global buffers: `audit_global(symbol_name="g_pDataBuffer")`
   - Audit all globals in suspicious function: `audit_globals_in_function(address="0x00401000")`
   - Check for shadowed globals: `list_shadowed_globals`

3. **Identify Hidden or Unreachable Logic**:
   - Find unreferenced / dead code: `find_dead_code`
   - Find gaps in disassembly / unanalyzed padding: `find_code_gaps`

---

## 3. Reporting Structure for Security Findings

When presenting security analysis or triage findings to the user, format using the following structure:

```markdown
### Binary Security Audit Summary

#### 1. Threat Classification & Capability Overview
- **Observed Behaviors**: [e.g. Memory Injection, C2 Beaconing]
- **Crypto Identified**: [e.g. AES-256 S-Box @ 0x0040A100, MD5 IVs @ 0x0040A500]
- **Evasion / Anti-Analysis**: [e.g. PEB BeingDebugged check @ 0x00401120]

#### 2. Extracted Indicators of Compromise (IOCs)
| Type | Value | Referencing Function | Notes |
| :--- | :--- | :--- | :--- |
| **C2 Domain** | `example-c2.com` | `fnConnectNetwork` @ `0x00402000` | Port 443 HTTPS |
| **Mutex** | `Global\ThreatMutex_01` | `fnSingleInstance` @ `0x00401050` | Persistence check |

#### 3. Critical API Call Chains
- `main` -> `Subroutine_401500` -> `VirtualAlloc(PAGE_EXECUTE_READWRITE)` -> `WriteProcessMemory`
```
