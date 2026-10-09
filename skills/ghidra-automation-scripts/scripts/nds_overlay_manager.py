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
