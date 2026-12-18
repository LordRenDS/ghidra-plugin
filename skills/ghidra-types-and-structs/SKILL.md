---
name: ghidra-types-and-structs
description: Data structure reconstruction and type management with Ghidra MCP. Use when creating/modifying structs, unions, enums, typedefs, calculating memory layouts and field offsets, and applying custom types to binary variables or memory buffers.
---

# Ghidra Types & Struct Reconstruction

Recover, define, and apply custom structures, enums, unions, and derived types using `ghidra-plugin_ghidra` (`bridge-mcp-ghidra`).

## 0. Lazy Tool Group Prerequisites
Load the required groups before calling type/symbol/comment tools:
- `load_tool_group(group="datatype")` — struct, enum, union, derived-type CRUD, `apply_data_type`, `clear_data`, `set_global`, `analyze_struct_field_usage`.
- `load_tool_group(group="analysis")` — `get_field_access_context` for assembly dereference context.
- `load_tool_group(group="symbol")` and `load_tool_group(group="comment")` — manual fallback for `rename_symbol` and `set_comment`.

Supported primitive & composite type strings:
- **Primitives**: `"dword"`, `"word"`, `"byte"`, `"int"`, `"short"`, `"char"`, `"uint"`, `"float"`, `"double"`, `"qword"`, `"longlong"`, `"bool"`, `"pointer"`
- **Arrays & User Types**: `"char[N]"`, `"byte[N]"`, `"dword[N]"`, `"PLAYER_DATA"`, `"PLAYER_DATA*"`

---

## 1. Structure Recovery Workflow

### Step 1: Discover Field Accesses & Offsets
- Analyze struct field usage patterns *(group `datatype`)*:
  `analyze_struct_field_usage(address="0x00401000", struct_name="PLAYER_DATA")`
- Inspect assembly dereferences for offsets *(group `analysis`)*:
  `get_field_access_context(struct_address="0x00408000", field_offset=20)`
- Find all functions referencing a data type or specific struct field *(group `datatype`)*:
  `find_type_users(type_name="PLAYER_DATA", field="nHealth", timeout_seconds=10)`

### Step 2: Create & Populate the Struct
Create a structure with initial fields JSON (or empty `fields="[]"` and append fields with `add_struct_field`):
```python
create_struct(
    name="PLAYER_DATA",
    fields='[{"name": "dwPlayerId", "type": "dword", "offset": 0}, {"name": "nHealth", "type": "int", "offset": 4}]',
)
```
Add or modify fields incrementally (or atomically in bulk with `fields=[...]`, which rejects overlapping defined fields unless `overwrite=True`):
```python
add_struct_field(struct_name="PLAYER_DATA", field_name="szName", field_type="char[32]", offset=8)
add_struct_field(struct_name="PLAYER_DATA", field_name="dwFlags", field_type="dword", offset=40)
add_struct_field(struct_name="PLAYER_DATA", field_name="pCurrentWeapon", field_type="pointer", offset=44)
```
To embed a struct by value or retype an existing field: `modify_struct_field(struct_name="PLAYER_DATA", field_name="pCurrentWeapon", new_type="WEAPON_DATA*")`.
To remove a field while preserving layout (`shrink=False` default; pass `shrink=True` to shift later fields):
`remove_struct_field(struct_name="PLAYER_DATA", field_name="dwFlags", shrink=False)`.

### Step 3: Verify Layout, Description & Resize
```python
get_struct_layout(struct_name="PLAYER_DATA")
resize_struct(name="PLAYER_DATA", new_size=256, preserve_fields=True)
```
Set, replace, or clear a structure's description without touching its layout *(group `comment`)*:
```python
set_comment(type="struct", struct_name="PLAYER_DATA", comment="Active player state struct")
```
(`get_struct_layout` includes the description for read-back.)

---

## 2. Enums, Unions & Derived Types

- **Enums**: `values` is a JSON object mapping member names to integer values; `size` must be `1`, `2`, `4`, or `8`:
  ```python
  create_enum(name="E_GAME_STATE", size=4, values='{"STATE_IDLE": 0, "STATE_ACTIVE": 1}')
  ```
- **Unions** *(replaces an existing union of the same name)*:
  ```python
  create_union(name="PACKET_PAYLOAD", fields='[{"name": "dwRaw", "type": "dword"}, {"name": "abBytes", "type": "byte[4]"}]')
  ```
- **Typedefs, Pointers & Arrays** *(all built via `create_derived_type`)*:
  ```python
  create_derived_type(kind="typedef", base_type="pointer", name="HANDLE_T")
  create_derived_type(kind="pointer", base_type="PLAYER_DATA", name="PPLAYER_DATA")
  create_derived_type(kind="array", base_type="PLAYER_DATA*", length=16, name="PLAYER_LIST")
  ```
- Search existing types via `find_data_types(pattern="*PLAYER*")` or `get_valid_data_types`.
- Delete a type safely (accepts category paths; checks users/applied data and refuses unless `force=True`):
  `delete_data_type(type_name="/Types/PLAYER_DATA", force=False)`

---

## 3. Applying Custom Types to Decompiler & Memory

1. **Local / Parameter Variables** *(default `function` group)*:
   ```python
   set_variable_type(function_address="0x00401000", variable_name="pVar", new_type="PLAYER_DATA*")
   rename_variables(function_address="0x00401000", variable_renames={"pVar": "pPlayer"})
   ```
   Or atomically: `set_variables(function="0x00401000", variables='{"pVar": {"name": "pPlayer", "type": "PLAYER_DATA*"}}', program="...")`.

2. **Global Struct Instance**:
   Prefer atomic `set_global`:
   ```python
   set_global(
       address="0x00408000",
       name="g_pMainPlayer",
       type_name="PLAYER_DATA",
       plate_comment="Global active local player state instance",
   )
   ```
   Or manually: `clear_data(address="0x00408000")` (if conflicting data units exist) → `apply_data_type(address="0x00408000", type_name="PLAYER_DATA", label="g_MainPlayer")` → `set_comment(address="0x00408000", comment="Global active local player instance", type="pre")`.
   For bulk data typing + labeling in one transaction: `apply_data_type(items=[{"address": "0x00408000", "type_name": "PLAYER_DATA", "label": "g_MainPlayer"}])`.

3. **Validate & Persist**:
   Re-decompile with `get_functions(address="0x00401000")` (or `force_decompile(address="0x00401000")`) to confirm member accesses appear cleanly, then call `save_program()`.
