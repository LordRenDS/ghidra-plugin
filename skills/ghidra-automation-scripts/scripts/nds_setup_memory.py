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
