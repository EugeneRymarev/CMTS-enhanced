"""Run the two patch routines on synthetic items without any game files."""
import struct
import unittest

import cmts531 as game

try:
    import unicorn
    from unicorn import x86_const as reg
except ImportError:
    unicorn = None


@unittest.skipIf(unicorn is None, "Optional garage tests require Unicorn")
class GarageTests(unittest.TestCase):
    def setUp(self):
        self.cpu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
        self.cpu.mem_map(game.LAYOUT, 0x106000)
        self.cpu.mem_write(game.VIEW, game.GROUP_ITEMS)
        self.cpu.mem_write(game.BADGE, game.DRAW_COUNT)
        self.cpu.mem_write(game.DIGITS, game.NUMBER_STROKES)
        # Stop at the first draw call, after the label has been formatted.
        self.cpu.mem_map(0x292000, 0x1000)
        self.cpu.mem_map(0x100000, 0x10000)
        self.sp, self.frame, self.ui = 0x101008, 0x102000, 0x103000
        self.cpu.reg_write(reg.UC_X86_REG_RBP, self.frame)
        self.cpu.reg_write(reg.UC_X86_REG_RSI, self.ui)
        world = 0x104000
        self.put(self.frame + 16, "Q", world)
        self.put(self.ui + 24, "Q", world + 0x7F8)

    def put(self, addr, fmt, *values):
        self.cpu.mem_write(addr, struct.pack("<" + fmt, *values))

    def read(self, addr, fmt):
        return struct.unpack("<" + fmt, self.cpu.mem_read(addr, struct.calcsize("<" + fmt)))

    def run_view(self, items):
        vector, array, first = 0x105000, 0x105100, 0x106000
        self.put(vector, "QQ", array, array + len(items) * 8)
        for index, (batch, wear) in enumerate(items):
            item = first + 0x140 * index
            self.put(array + index * 8, "Q", item)
            self.put(item + 0x20, "dQ", wear, 0x109000)
            self.put(item + 0x128, "I", batch)
        before = self.cpu.mem_read(first, len(items) * 0x140)
        self.cpu.reg_write(reg.UC_X86_REG_RAX, vector)
        self.cpu.reg_write(reg.UC_X86_REG_RSP, self.sp)
        self.put(self.sp, "Q", game.LAYOUT)
        self.cpu.emu_start(game.VIEW, game.LAYOUT, count=100000)
        self.assertEqual(self.cpu.reg_read(reg.UC_X86_REG_RIP), game.LAYOUT)
        self.assertEqual(before, self.cpu.mem_read(first, len(before)))
        start, end = self.read(game.GRID, "QQ")
        return self.read(game.GRID + 0x80020, f"{(end - start) // 8}I")

    def label(self, index):
        self.cpu.reg_write(reg.UC_X86_REG_R15, index)
        self.cpu.reg_write(reg.UC_X86_REG_RSP, self.sp)
        self.cpu.emu_start(game.BADGE, 0x292310, count=500)
        self.assertEqual(self.cpu.reg_read(reg.UC_X86_REG_RIP), 0x292310)
        frame = self.sp - 0x68
        length, = self.read(frame + 0x40, "I")
        glyphs = self.cpu.mem_read(frame + 0x58, length)
        return "".join("0123456789%.<"[i] for i in reversed(glyphs))

    def test_returned_items_from_different_batches(self):
        items = [(1, 0)] * 18 + [(2, 0), (3, .02659), (4, .03542), (5, 0)]
        self.assertEqual(self.run_view(items), (20, 1, 1))
        self.assertEqual([self.label(i) for i in range(3)], ["20", "2.66%", "3.54%"])

    def test_equal_wear_stays_separate(self):
        self.assertEqual(self.run_view([(1, .25), (1, .25)]), (1, 1))
        self.assertEqual(self.label(1), "25.00%")

    def test_single_item_and_wear_boundaries(self):
        for wear, expected in [(.000001, "<0.01%"), (.0001, "0.01%"),
                               (.999999, "99.99%"), (1, "100%")]:
            with self.subTest(wear=wear):
                self.assertEqual(self.run_view([(1, wear)]), (1,))
                self.assertEqual(self.label(0), expected)
