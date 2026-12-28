"""Run the case routines against synthetic items without distributing game code."""
import struct
import unittest

import cases531

try:
    import unicorn
    from unicorn import x86_const as reg
except ImportError:
    unicorn = None


@unittest.skipIf(unicorn is None, "Optional case tests require Unicorn")
class CaseTests(unittest.TestCase):
    def setUp(self):
        self.cpu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
        self.cpu.mem_map(0, 0x400000)
        for addr, code, _ in cases531.ROUTINES:
            self.cpu.mem_write(addr, code)
        self.world, self.old, self.new = 0x200000, 0x210000, 0x220000
        self.board, self.drive = 0x230000, 0x231000
        self.vector, self.slots = 0x240000, 0x250000
        self.put(self.world + 0x6e8, "Q", self.new)
        for item, kind, subtype in [(self.old, 5, 4), (self.new, 5, 4),
                                    (self.board, 6, 0), (self.drive, 10, 0)]:
            self.put(item + 0x28, "Q", item + 0x400)
            self.put(item + 0x630, "ii", kind, subtype)
        self.put(self.new + 0x5a0, "QQ", self.slots, self.slots + 0x110)
        self.put(self.slots, "5i", 6, 19, 27, 240, 270)
        self.put(self.slots + 0x88, "5i", 10, 55, 300, 240, 60)
        self.put(self.drive + 0x400, "ii", 80, 10)
        self.put(self.old + 0x58, "QQQ", self.vector, self.vector + 16, self.vector + 32)
        self.put(self.vector, "QQ", self.board, self.drive)
        self.put(self.board + 0x58, "QQQ", 0x260000, 0x260008, 0x260010)
        self.put(self.old + 0xd8, "d", 0.85)
        self.events = []
        self.destination = self.new
        for addr in (0x167ec0, 0xd2c0, 0x1950c0, 0x19e260):
            self.cpu.mem_write(addr, b"\xc3")
            self.cpu.hook_add(unicorn.UC_HOOK_CODE, self.native, begin=addr, end=addr)

    def put(self, address, fmt, *values):
        self.cpu.mem_write(address, struct.pack("<" + fmt, *values))

    def get(self, address, fmt="Q"):
        return struct.unpack("<" + fmt, self.cpu.mem_read(address, struct.calcsize("<" + fmt)))

    def native(self, cpu, address, size, data):
        arg = cpu.reg_read(reg.UC_X86_REG_RCX)
        if address == 0x167ec0:
            slot = cpu.reg_read(reg.UC_X86_REG_RDX)
            result = self.get(arg + 0x230, "i") == self.get(slot, "i")
            cpu.reg_write(reg.UC_X86_REG_RAX, int(result))
        elif address == 0xd2c0:
            self.events.append("fetch")
            cpu.reg_write(reg.UC_X86_REG_RAX, self.destination)
        elif address == 0x1950c0:
            self.events.append(("jobs", self.get(self.old + 0x58)[0]))
        else:
            self.events.append(("price", self.get(arg + 0x58, "QQ")))

    def invoke(self, offset=0x280, first=None):
        self.cpu.reg_write(reg.UC_X86_REG_RCX, first or self.world)
        self.cpu.reg_write(reg.UC_X86_REG_RDX, self.old)
        self.cpu.reg_write(reg.UC_X86_REG_RSP, 0x3ffff8)
        self.put(0x3ffff8, "Q", 0x1000)
        self.cpu.emu_start(offset, 0x1000, count=100000)
        self.assertEqual(self.cpu.reg_read(reg.UC_X86_REG_RIP), 0x1000)
        return self.cpu.reg_read(reg.UC_X86_REG_RAX)

    def test_transfer_and_remap(self):
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.events, ["fetch", ("jobs", self.vector)])
        self.assertEqual(self.get(self.new + 0x58, "QQQ"),
                         (self.vector, self.vector + 16, self.vector + 32))
        self.assertEqual(self.get(self.old + 0x58, "QQQ"), (0, 0, 0))
        self.assertEqual(self.get(self.board + 0x58, "QQQ"), (0x260000, 0x260008, 0x260010))
        self.assertEqual(self.get(self.drive + 0x50, "3h"), (55, 300, 1))
        self.assertEqual(self.get(self.new + 0xd8, "d"), (0.85,))

    def test_block_before_purchase(self):
        self.put(self.new + 0x60, "Q", 8)
        self.assertEqual(self.invoke(), 0)
        self.put(self.new + 0x60, "Q", 0)
        self.put(self.drive + 0x400, "i", 250)
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(self.events, [])
        self.assertEqual(self.get(self.old + 0x58), (self.vector,))

    def test_purchase_failed(self):
        self.destination = 0
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(self.events, ["fetch"])
        self.assertEqual(self.get(self.old + 0x58), (self.vector,))

    def test_empty_valuation_is_temporary(self):
        self.invoke(0x3e0, self.old)
        self.assertEqual(self.events, [("price", (self.vector, self.vector))])
        self.assertEqual(self.get(self.old + 0x60), (self.vector + 16,))

    def test_unrelated_equipment_keeps_native_behavior(self):
        self.put(self.old + 0x634, "i", 23)
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.get(self.old + 0x58), (self.vector,))
        self.assertEqual(self.get(self.new + 0x58), (0,))
