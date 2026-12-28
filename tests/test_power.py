"""Test the new UI code against synthetic rooms, with no game files."""
import struct
import unittest

import cmts531 as game

try:
    import unicorn
    from unicorn import x86_const as reg
except ImportError:
    unicorn = None


@unittest.skipIf(unicorn is None, "Optional power tests require Unicorn")
class PowerTests(unittest.TestCase):
    def setUp(self):
        self.cpu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
        self.cpu.mem_map(0x1000, 0x460000)
        for addr, code, _ in game.POWER_CODE:
            self.cpu.mem_write(addr, code)
        self.ui, self.room = 0x300000, 0x310000
        self.put(self.ui + 0x1B8, "Q", self.room)
        self.events = []
        self.stub(0x19EFE0, "get")
        self.stub(0x1A1210, "start")
        self.stub(0x1E24B0, "refresh")
        self.stub(0x195DC0, "wake")
        self.stub(0x1CF7E0, "stats")
        self.stub(0x1D9EB0, "task")

    def put(self, addr, fmt, *values):
        self.cpu.mem_write(addr, struct.pack("<" + fmt, *values))

    def stub(self, addr, action):
        def on_call(cpu, pc, size, data):
            obj = cpu.reg_read(reg.UC_X86_REG_RCX)
            if action == "get":
                value = int.from_bytes(cpu.mem_read(obj + 8, 8), "little")
                cpu.reg_write(reg.UC_X86_REG_XMM0, value)
                return
            self.events.append((action, obj))
            if action == "start":
                self.assertEqual(cpu.reg_read(reg.UC_X86_REG_RDX), 1)
                self.assertEqual(cpu.reg_read(reg.UC_X86_REG_R8), 1)
                self.put(obj + 8, "d", 20.0)
                cpu.reg_write(reg.UC_X86_REG_RAX, 1)

        self.cpu.mem_write(addr, b"\xc3")
        self.cpu.hook_add(unicorn.UC_HOOK_CODE, on_call, begin=addr, end=addr)

    def click(self, hover, task=21):
        self.events.clear()
        self.put(self.ui + 0x2C0, "I", hover)
        self.put(0x400008, "Q", 0x1000)
        self.cpu.reg_write(reg.UC_X86_REG_RSP, 0x400008)
        self.cpu.reg_write(reg.UC_X86_REG_RCX, self.ui)
        self.cpu.reg_write(reg.UC_X86_REG_RDX, task)
        self.cpu.emu_start(game.POWER_CALLS[0x2DCCF], 0x1000, count=100000)
        self.assertEqual(self.cpu.reg_read(reg.UC_X86_REG_RIP), 0x1000)
        self.assertEqual(self.cpu.reg_read(reg.UC_X86_REG_RSP), 0x400010)

    def test_mixed_rack_and_floor(self):
        rack, fpga, asic, worn, running, floor, ac = range(0x320000, 0x327000, 0x1000)
        for item, kind in zip((rack, fpga, asic, worn, running, floor, ac),
                              (5, 22, 21, 22, 22, 22, 24)):
            self.put(item + 0x28, "Q", item + 0x200)
            self.put(item + 0x434, "I", kind)
        self.put(worn + 0x20, "d", 1.0)
        self.put(running + 8, "d", 30.0)
        self.put(self.room + 0x148, "QQ", 0x330000, 0x330018)
        self.put(0x330000, "QQQ", rack, floor, ac)
        self.put(rack + 0x58, "QQ", 0x330100, 0x330120)
        self.put(0x330100, "QQQQ", fpga, asic, worn, running)
        tail = [("wake", self.room + 0x120), ("stats", self.ui)]
        self.click(6)
        self.assertEqual(self.events, [("start", fpga), ("refresh", self.room),
                                       ("start", floor), ("refresh", self.room)] + tail)
        self.click(6)
        self.assertEqual(self.events, [])
        self.click(7)
        self.assertEqual(self.events, [("start", asic), ("refresh", self.room)] + tail)

    def test_empty_room_and_existing_tasks(self):
        self.click(6)
        self.assertEqual(self.events, [])
        for hover, task in [(5, 21), (5, 22), (6, 1), (7, 2)]:
            self.click(hover, task)
            self.assertEqual(self.events, [("task", self.ui)])
