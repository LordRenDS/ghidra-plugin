---
name: ghidra-types-and-structs
description: Data structure reconstruction and type management with Ghidra MCP. Use when creating/modifying structs, unions, enums, typedefs, calculating memory layouts and field offsets, and applying custom types to binary variables or memory buffers.
---

# Ghidra Types & Struct Reconstruction

This skill guides the process of recovering, defining, and applying complex data structures, enums, unions, and custom types using Ghidra MCP tools.

---

## 1. Structure Recovery Workflow

When reverse engineering a structure from disassembly or decompiled code (e.g. pointer offsets `*(DWORD*)(pObj + 0x14)`):

### Step 1: Discover Field Accesses & Offsets
1. **Analyze Struct Field Usage**:
   - `analyze_struct_field_usage(function_address="0x00401000", variable_name="pObj")` — identifies memory offsets accessed on pointer variables.
   - `get_field_access_context(address="0x00401000")` — inspects exact dereferences at instructions.

### Step 2: Create the Struct Container
```python
# Create a new struct with an initial estimated size in bytes
create_struct(name="PLAYER_DATA", size=128)
```

### Step 3: Populate Fields at Exact Offsets
Add fields one by one with appropriate types and Hungarian names:
```python
# Offset 0x00: Player ID (DWORD)
add_struct_field(struct_name="PLAYER_DATA", field_name="dwPlayerId", data_type="dword", offset=0)

# Offset 0x04: Health (int)
add_struct_field(struct_name="PLAYER_DATA", field_name="nHealth", data_type="int", offset=4)

# Offset 0x08: Player Name (char[32])
add_struct_field(struct_name="PLAYER_DATA", field_name="szName", data_type="char[32]", offset=8)

# Offset 0x28: Flags (DWORD)
add_struct_field(struct_name="PLAYER_DATA", field_name="dwFlags", data_type="dword", offset=40)

# Offset 0x2C: Pointer to weapon struct
add_struct_field(struct_name="PLAYER_DATA", field_name="pCurrentWeapon", data_type="pointer", offset=44)
```

### Step 4: Verify Layout and Alignment
Always check the resulting memory map:
```python
# Returns full list of fields, offsets, sizes, and any internal padding
get_struct_layout(name="PLAYER_DATA")
```
If trailing fields were discovered later, expand the struct size:
```python
resize_struct(struct_name="PLAYER_DATA", new_size=256)
```

---

## 2. Enums, Unions & Type Definitions

### Creating Enumerations (Bitflags or State Machines)
```python
# Create enum with size (e.g., 4 bytes for DWORD enum)
create_enum(name="E_GAME_STATE", size=4)
# (Can be applied to variables and function parameters)
```

### Creating Unions
```python
# For overlapping memory representations (e.g. packet payloads)
create_union(name="PACKET_PAYLOAD", size=64)
```

### Creating Typedefs & Complex Pointers
```python
# Define aliases or typed pointers
create_typedef(name="HANDLE_T", base_type="pointer")
create_pointer_type(name="PPLAYER_DATA", target_type="PLAYER_DATA")
create_array_type(name="PLAYER_LIST", element_type="PLAYER_DATA*", element_count=16)
```

---

## 3. Applying Custom Types to Decompiler & Memory

Once defined, apply the custom structures to functions and variables:

1. **Apply to Local Pointer Variable**:
   ```python
   # Changes 'int* pVar' to 'PLAYER_DATA* pPlayer' in decompiler
   set_variable_type(function_address="0x00401000", variable_name="pVar", data_type="PLAYER_DATA*")
   rename_variables(function_address="0x00401000", variables={"pVar": "pPlayer"})
   ```

2. **Apply to Global Struct Instance in Memory**:
   ```python
   # Apply 3-step pattern
   apply_data_type(address="0x00408000", type_name="PLAYER_DATA")
   rename_symbol(address="0x00408000", new_name="g_MainPlayer")
   set_comment(address="0x00408000", comment="Global active local player instance", type="pre")
   ```

3. **Validate Resulting Decompilation**:
   Call `decompile_function(address="0x00401000")` to verify that raw offset calculations (e.g. `*(int*)(param + 4)`) have transformed into readable struct member accesses (e.g. `pPlayer->nHealth`).
