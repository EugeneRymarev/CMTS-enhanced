"""Run the case routines against synthetic items without distributing game code."""
import struct
import unittest

from cmts import cases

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
        for addr, code, _ in cases.ROUTINES:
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
        for addr in (0x167ec0, 0xd2c0, 0x1950c0, 0x19e260, 0x1a1880, 0xf1cf0):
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
            kind = self.get(arg + 0x230, "i")[0]
            result = kind == self.get(slot, "i")[0]
            if kind in (7, 9, 10):
                gen = self.get(arg + 0x23c, "i")[0]
                result &= (kind == 7 and gen == 0) or gen == self.get(slot + 0x38, "h")[0]
            cpu.reg_write(reg.UC_X86_REG_RAX, int(result))
        elif address == 0x1a1880:
            self.events.append(("reset", arg))
        elif address == 0xf1cf0:
            self.assertEqual(arg, self.world + 0x7f8)
            self.assertEqual(cpu.reg_read(reg.UC_X86_REG_R8), 1)
            item = cpu.reg_read(reg.UC_X86_REG_RDX)
            self.assertNotIn(item, self.children(self.old))
            self.events.append(("garage", item))
            for r in (reg.UC_X86_REG_RAX, reg.UC_X86_REG_RCX, reg.UC_X86_REG_RDX,
                      reg.UC_X86_REG_R8, reg.UC_X86_REG_R9, reg.UC_X86_REG_R10, reg.UC_X86_REG_R11):
                cpu.reg_write(r, 0xdeadbeef)
        elif address == 0xd2c0:
            self.events.append("fetch")
            cpu.reg_write(reg.UC_X86_REG_RAX, self.destination)
        elif address == 0x1950c0:
            self.events.append(("jobs", self.get(self.old + 0x58)[0]))
        else:
            self.events.append(("price", self.get(arg + 0x58, "QQ")))

    def invoke(self, offset=0x2a0, first=None):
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
        self.assertEqual(self.events, [])
        self.assertEqual(self.get(self.old + 0x58), (self.vector,))

    def test_purchase_failed(self):
        self.destination = 0
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(self.events, ["fetch"])
        self.assertEqual(self.get(self.old + 0x58), (self.vector,))

    def test_empty_valuation_is_temporary(self):
        self.invoke(0x420, self.old)
        self.assertEqual(self.events, [("price", (self.vector, self.vector))])
        self.assertEqual(self.get(self.old + 0x60), (self.vector + 16,))

    def test_unrelated_equipment_keeps_native_behavior(self):
        self.put(self.old + 0x634, "i", 23)
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.get(self.old + 0x58), (self.vector,))
        self.assertEqual(self.get(self.new + 0x58), (0,))

    def motherboard(self):
        for item in (self.old, self.new):
            self.put(item + 0x630, "ii", 6, 0)
        parts = [0x270000 + i * 0x1000 for i in range(6)]
        # Source order differs from the target layout. Two identical GPUs need
        # distinct PCIe positions and a motherboard SSD needs its own M.2 slot.
        for item, (kind, gen) in zip(parts, [(9, 3), (8, 0), (7, 3), (8, 0), (10, 2), (9, 3)]):
            self.put(item + 0x28, "Q", item + 0x400)
            self.put(item + 0x630, "iiii", kind, 0, 0, gen)
            self.put(item + 0x20, "d", 0.375)
        self.put(self.vector, "6Q", *parts)
        self.put(self.old + 0x58, "QQQ", self.vector, self.vector + 48, self.vector + 48)
        self.put(self.new + 0x5a8, "Q", self.slots + 6 * 0x88)
        for n, (kind, gen) in enumerate([(7, 3), (8, 0), (8, 0), (9, 3), (9, 3), (10, 2)]):
            addr = self.slots + n * 0x88
            self.put(addr, "5i", kind, 15 + n, 25 + n, 64, 23)
            self.put(addr + 0x38, "h", gen)
        return parts

    def test_board_slots_and_wear(self):
        parts = self.motherboard()
        self.invoke(0x420, self.old)
        self.assertEqual(self.events, [("price", (self.vector, self.vector))])
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.get(self.old + 0x58), (0,))
        self.assertEqual(self.get(self.new + 0x58), (self.vector,))
        self.assertEqual(self.get(self.vector, "6Q"), tuple(parts))
        for item, n in zip(parts, [3, 1, 0, 2, 5, 4]):
            self.assertEqual(self.get(item + 0x50, "3h"), (15 + n, 25 + n, n))
            self.assertEqual(self.get(item + 0x20, "d"), (0.375,))

    def children(self, item):
        start, end = self.get(item + 0x58, "QQ")
        return [self.get(pos)[0] for pos in range(start, end, 8)]

    def check_split(self, parts, dropped):
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.children(self.old), [])
        self.assertEqual(self.children(self.new), [p for p in parts if p not in dropped])
        expected = ["fetch", ("jobs", self.vector)]
        for p in dropped:
            expected.extend([("reset", p), ("garage", p)])
        self.assertEqual(self.events, expected)
        for p in parts:
            self.assertEqual(self.get(p + 0x20, "d"), (0.375,))

    def test_partial_board_transfer(self):
        parts = self.motherboard()
        self.put(self.slots + 0x38, "h", 4)  # CPU socket changed
        self.put(self.slots + 2 * 0x88, "i", 7)  # only one GPU fits
        self.put(self.slots + 4 * 0x88 + 0x38, "h", 5)  # one DDR3 socket left
        self.check_split(parts, [parts[2], parts[3], parts[5]])
        for p, n in zip(self.children(self.new), [3, 1, 5]):
            self.assertEqual(self.get(p + 0x50, "3h"), (15 + n, 25 + n, n))

    def test_all_parts_returned(self):
        parts = self.motherboard()
        self.put(self.new + 0x5a8, "Q", self.slots)
        self.check_split(parts, parts)

    def test_missing_m2(self):
        parts = self.motherboard()
        self.put(self.new + 0x5a8, "Q", self.slots + 5 * 0x88)
        self.check_split(parts, [parts[4]])

    def test_reassign_universal_cpu(self):
        parts = self.motherboard()
        self.put(parts[0] + 0x630, "iiii", 7, 0, 0, 0)
        self.put(self.slots + 4 * 0x88, "i", 7)
        self.put(self.slots + 4 * 0x88 + 0x38, "h", 4)
        self.check_split(parts, [])
        self.assertEqual(self.get(parts[0] + 0x54, "h"), (4,))
        self.assertEqual(self.get(parts[2] + 0x54, "h"), (0,))

    def test_no_detach_on_failed_purchase(self):
        parts = self.motherboard()
        self.put(self.new + 0x5a8, "Q", self.slots)
        self.destination = 0
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(self.events, ["fetch"])
        self.assertEqual(self.children(self.old), parts)
        self.assertEqual(self.children(self.new), [])

    def test_occupied_board_skipped(self):
        parts = self.motherboard()
        self.put(self.new + 0x60, "Q", 8)
        self.assertEqual(self.invoke(), 0)
        self.assertEqual(self.children(self.old), parts)
        self.assertFalse(self.events)

    def test_oversized_drive_returns_to_garage(self):
        self.put(self.drive + 0x400, "i", 250)
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.children(self.new), [self.board])
        self.assertEqual(self.events[-2:], [("reset", self.drive), ("garage", self.drive)])

    def test_unmatched_board_keeps_children(self):
        self.put(self.slots, "i", 12)
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.children(self.new), [self.drive])
        self.assertEqual(self.events[-2:], [("reset", self.board), ("garage", self.board)])
        self.assertEqual(self.get(self.board + 0x58), (0x260000,))
        self.assertEqual(self.get(self.drive + 0x54, "h"), (1,))

    def test_unsupported_psu_resets_efficiency_on_retained_tree(self):
        psu, cpu = 0x280000, 0x281000
        self.put(psu + 0x28, "Q", psu + 0x400)
        self.put(psu + 0x630, "i", 11)
        self.put(self.vector + 16, "Q", psu)
        self.put(self.old + 0x60, "Q", self.vector + 24)
        self.put(0x260000, "Q", cpu)
        self.put(self.new + 0xd8, "d", 1.0)
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.children(self.new), [self.board, self.drive])
        self.assertEqual(self.events[-2:], [("reset", psu), ("garage", psu)])
        for item in (self.new, self.board, cpu, self.drive):
            self.assertEqual(self.get(item + 0xd8, "d"), (1.0,))

    def test_empty_case_when_nothing_fits(self):
        self.put(self.new + 0x5a8, "Q", self.slots)
        self.assertEqual(self.invoke(), self.new)
        self.assertEqual(self.children(self.old), [])
        self.assertEqual(self.children(self.new), [])
        self.assertEqual([p for event, p in self.events[1:] if event == "garage"],
                         [self.board, self.drive])
