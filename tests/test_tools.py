"""Execute the x64 hooks in isolation, with synthetic game objects and SDL."""
import struct
import unittest

from cmts.payloads import controls_sd

try:
    import unicorn
    from unicorn import x86_const as reg
except ImportError:
    unicorn = None


@unittest.skipIf(unicorn is None, "Optional controls tests require Unicorn")
class ControlsTests(unittest.TestCase):
    def setUp(self):
        self.cpu = unicorn.Uc(unicorn.UC_ARCH_X86, unicorn.UC_MODE_64)
        self.cpu.mem_map(0, 0x900000)
        self.w, self.ev, self.opt = 0x700000, 0x720000, 0x436500
        self.obj, self.src, self.dst = 0x730000, 0x740000, 0x750000
        self.put(self.w + 0x30, 'Q', 0x760000)
        self.put(self.opt, 'BB', 1, 7)
        self.cpu.mem_write(0x580000, controls_sd.CODE)
        self.put(0x580000 + controls_sd.BIAS, 'I', 0x57f000)
        self.stub(0xfbd50, lambda: 0)
        self.stub(0x28dc10, lambda: 42)
        self.stub(0x1cc300, lambda: 1)
        self.stub(0x2b300, lambda: self.r('R8'))
        self.stub(0x24fe0, lambda: 0)
        self.stub(0x6f40, self.assign)
        self.heap = 0x800000
        self.put(0x33e1b0, 'Q', 0x500010)
        self.put(0x33e1a8, 'Q', 0x500020)
        self.stub(0x500010, lambda: 1)
        self.cpu.mem_write(0x500020, b'\x31\xc0\xc3')

    def put(self, a, fmt, *v):
        self.cpu.mem_write(a, struct.pack('<' + fmt, *v))

    def get(self, a, fmt='Q'):
        return struct.unpack('<' + fmt, self.cpu.mem_read(a, struct.calcsize('<' + fmt)))[0]

    def r(self, name, v=None):
        n = getattr(reg, 'UC_X86_REG_' + name)
        if v is None:
            return self.cpu.reg_read(n)
        self.cpu.reg_write(n, v)

    def stub(self, address, fun):
        self.cpu.mem_write(address, b'\xc3')

        def call(*_):
            result = fun()
            if result is not None:
                self.r('RAX', result)
        self.cpu.hook_add(unicorn.UC_HOOK_CODE, call, begin=address, end=address)

    def assign(self):
        dst, text, n = self.r('RCX'), self.r('RDX'), self.r('R8')
        self.heap += 256
        self.cpu.mem_write(self.heap, bytes(self.cpu.mem_read(text, n + 1)))
        self.put(dst, 'QQQQ', self.heap, 0, n, 255)
        return dst

    def run_hook(self, site, *args):
        self.r('RSP', 0x6ffff8)
        self.put(0x6ffff8, 'Q', 0x600000)
        for name, arg in zip(('RCX', 'RDX', 'R8', 'R9'), args):
            self.r(name, arg)
        for i, arg in enumerate(args[4:]):
            self.put(0x700020 + 8*i, 'Q', arg)
        self.cpu.emu_start(0x580000 + controls_sd.CALLS[site][1], 0x600000, count=2000000)
        self.assertEqual(self.r('RIP'), 0x600000)
        return self.r('EAX')

    def test_room_dimensions_append_to_localized_area(self):
        def append_suffix():
            self.assertEqual(self.r('RCX'), self.dst)
            suffix = bytes(self.cpu.mem_read(self.r('RDX'), self.r('R8')))
            self.assertEqual(suffix.decode(), expected)
            return self.dst

        self.stub(0x6e90, append_suffix)
        self.r('RSI', self.w)
        self.cpu.mem_write(self.src, b')')
        for width, height, expected in ((46, 46, ') · 46 × 46'), (12, 6, ') · 12 × 6'),
                                        (6, 12, ') · 6 × 12'), (1, 1, ') · 1 × 1'),
                                        (0, 5, ')'), (7, -1, ')'), (0, 0, ')')):
            self.put(self.w + 0x96c8, 'Q', self.obj if width or height else 0)
            self.put(self.obj + 0x20, 'ii', width, height)
            self.assertEqual(self.run_hook(0x43490, self.dst, self.src, 1), self.dst)

    def key(self, scan, up=False, repeat=0):
        self.r('RDI' if up else 'RBP', self.ev)
        self.put(self.ev + 13, 'BxxI', repeat, scan)
        return self.run_hook(0x28e40e if up else 0x28e32a, self.w-0x30, 999)

    def test_world_shortcuts_respect_each_checkbox(self):
        # World::onKeyDown runs before key2input and can already have saved
        # the game, toggled the dust layer or relocated the founder.
        seen = []
        self.stub(0xc44b0, lambda: seen.append((self.r('RCX'), self.r('EDX'))))
        for flags in (0, 4, 6, 2, 0, 7, 1):
            self.put(self.opt+1, 'B', flags)
            for scan, symbol, bit in ((26, 'w', 4), (4, 'a', 4), (22, 's', 4),
                                      (7, 'd', 4), (21, 'r', 2), (11, 'h', 0)):
                for repeat in (0, 1):
                    seen.clear()
                    self.put(self.ev+13, 'BxxI', repeat, scan)
                    self.r('RBP', self.ev)
                    self.run_hook(0x28e31f, self.w, ord(symbol))
                    expected = [] if flags & bit else [(self.w, ord(symbol))]
                    self.assertEqual(seen, expected, (flags, symbol, repeat))
                    mapped = self.key(scan, repeat=repeat)
                    self.assertEqual(mapped, 0 if flags & bit else 42)
                    self.key(scan, up=True)

    def test_disabled_repeat_text_modal_and_rotate(self):
        self.put(self.opt+1, 'B', 0)
        self.assertEqual(self.key(20), 42)
        self.put(self.opt+1, 'B', 7)
        self.put(self.w+0x10b8, 'B', 1)
        self.assertEqual(self.key(20), 42)
        self.put(self.w+0x10b8, 'B', 0)
        self.key(20, repeat=1)
        self.assertEqual(self.get(self.opt+2, 'B'), 0)
        self.key(20)
        self.assertEqual(self.get(self.opt+2, 'B'), 1)
        self.run_hook(0x69fdc, self.w, self.ev, 0)
        self.assertEqual(self.get(self.opt+2, 'B'), 0)
        self.key(21)
        self.put(self.w+0xeb8, 'Q', self.obj)
        self.assertEqual(self.run_hook(0x257f5, self.w, self.src, 0), 2)
        self.assertEqual(self.run_hook(0x257f5, self.w, self.src, 0), 0)

    def test_movement(self):
        for scan, dx, dy in [(26, 0, 1), (7, 1, 1), (22, 1, 0), (4, 0, 0)]:
            self.key(scan)
            self.run_hook(0xe4962, 0, self.ev+48)
            self.assertEqual((self.get(self.ev+48, 'i'), self.get(self.ev+52, 'i')), (dx, dy))
        for scan in (26, 7, 22, 4):
            self.key(scan, up=True)
        self.assertEqual(self.get(self.opt+3, 'B'), 0)

    def test_garage_before_one_paid_purchase(self):
        held, shop, box, template = self.w+0xeb8, 0x77a000, 0x77b000, 0x77c000
        stock = [1234]
        self.put(self.src+0x198, 'Q', self.obj)
        self.put(self.obj+0x28, 'Q', self.obj+0x400)
        self.put(self.w+0x420, 'Q', shop)
        self.put(shop+8, 'Q', box)
        self.put(box+0x28, 'QQ', box+64, box+72)
        self.put(box+64, 'Q', template)
        self.put(template+0x28, 'Q', self.obj+0x400)
        cash = [49]
        costs = []

        def grab():
            self.assertEqual(self.r('RDX'), self.obj)
            self.put(held, 'Q', stock.pop() if stock else 0)
            return self.get(held)

        def number(n):
            self.r('XMM0', int.from_bytes(struct.pack('<d', n), 'little'))

        self.stub(0xb86a0, grab)
        self.stub(0x19e160, lambda: number(25))
        self.stub(0x1b99c0, lambda: number(50))
        self.stub(0x1b9bf0, lambda: number(cash[0]))
        self.stub(0x2ebdbc, lambda: 0x77d000)
        self.stub(0xba10, lambda: self.assertEqual(self.r('RDX'), template))
        self.stub(0x1a12d0, lambda: None)
        self.stub(0xf1cf0, lambda: stock.append(self.r('RDX')))
        self.stub(0xaef40, lambda: costs.append(self.r('XMM1') & ((1 << 64)-1)))
        self.stub(0x29cb20, lambda: None)
        for expected in (1234, 0, 0x77d000):
            self.put(held, 'Q', 0)
            self.key(20)
            self.run_hook(0x257f5, self.w, self.src, 0)
            self.assertEqual(self.get(held), expected)
            if not expected:
                cash[0] = 50
        self.assertEqual(costs, [int.from_bytes(struct.pack('<d', -50), 'little')])

        # Shelf, tile and component placement reuse the garage-first path.
        self.put(self.ev, 'QQ', self.obj, 0)
        self.put(0x760000+0x1298, 'B', 1)
        for site in (0x2ef38, 0x43f08, 0x47d08):
            for item in (1234, 0x77d000):
                self.put(held, 'Q', 0)
                if item == 1234:
                    stock.append(item)
                self.run_hook(site, self.w, self.ev if site == 0x2ef38 else self.obj, 0, 0)
                self.assertEqual(self.get(held), item)
        self.assertEqual(costs, [int.from_bytes(struct.pack('<d', -50), 'little')]*4)
        self.put(0x760000+0x1298, 'B', 0)
        self.run_hook(0x43f08, self.w, self.obj)
        self.assertEqual(len(costs), 4)

    def number(self, value):
        self.r('XMM0', struct.unpack('<Q', struct.pack('<d', value))[0])

    def test_trade_wheel_dialog_and_hover(self):
        ui, editor = self.w+0x16d0, self.w+0x10b8
        self.stub(0x23d00, lambda: 1)
        self.stub(0x20e00, lambda: self.obj)
        self.stub(0x1eece0, lambda: self.number(price))
        self.stub(0x20930, lambda: self.put(self.r('R8'), 'd', self.get(ui+72, 'd')))
        self.stub(0x23c470, lambda: self.number(float(self.read_string(editor+120) or 0)))
        fallback = []
        self.stub(0xc5610, lambda: fallback.append(self.r('R8D')))
        self.put(editor+0x210, 'Q', self.ev)
        self.put(self.ev, 'QQ', 0x344690, self.w)
        self.put(ui+0x458, 'B', 1)
        self.put(ui+0x3b8, 'Q', self.w+64)
        self.put(self.w+64, 'dd', 1, 1e12)
        self.put(ui+80, 'd', 1e12)
        for mode in (2, 3):
            self.put(self.obj+0x88, 'd', 1e12 if mode==3 else 0)
            self.put(ui+16, 'I', mode)
            for price, step in ((0.00049, 100000), (1, 10000), (99.99, 10000), (100, 1000)):
                self.put(editor, 'B', 0)
                self.put(ui+72, 'd', 0.125)
                self.run_hook(0x28e626, self.w, 0, 1)
                self.assertEqual(self.get(ui+72, 'd'), step)
                self.put(editor, 'B', 1)
                self.put(editor+120, 'QQQQ', 0, 0, 0, 15)
                self.run_hook(0x28e626, self.w, 0, 2)
                self.assertEqual(self.read_string(editor+120), str(2*step))
                self.run_hook(0x28e626, self.w, 0, -3)
                self.assertEqual(self.read_string(editor+120), '0')
        self.put(self.ev, 'Q', 0x344658)  # fiat dialog
        self.run_hook(0x28e626, self.w, 0, 1)
        self.assertEqual(fallback, [1])
        # Windows x64 passes the second argument in XMM1.
        self.r('XMM1', struct.unpack('<Q', struct.pack('<d', 1e12))[0])
        self.run_hook(0x9a02c, self.obj, 0, 8, 44)
        self.assertEqual(self.read_string(self.obj), '1,000,000,000,000')

    def test_sale_wheel_limits_both_inputs_to_full_steps(self):
        ui, editor = self.w+0x16d0, self.w+0x10b8
        self.put(ui+16, 'I', 3)
        self.put(ui+0x458, 'B', 1)
        self.stub(0x20e00, lambda: self.obj)
        self.stub(0x1eece0, lambda: self.number(price))
        self.stub(0x23d00, lambda: 1)
        self.stub(0x20930, lambda: self.put(self.r('R8'), 'd', initial))
        self.stub(0x23c470, lambda: self.number(initial))
        self.put(editor+0x210, 'Q', self.ev)
        self.put(self.ev, 'QQ', 0x344690, self.w)
        for price, step in ((.00049, 100000), (1, 10000), (99.99, 10000), (100, 1000)):
            for balance, initial, delta, expected in (
                    (0, 0, 1, 0), (step-.01, 0, 10, 0),
                    (step, 0, 5, step), (2*step+.5, step, 12, 2*step),
                    (2*step+.5, 2*step+.5, -1, 2*step),
                    (2*step, 2*step, -1, step), (step, step, -9, 0),
                    (2e12, 1e12, 1, 1e12)):
                self.put(self.obj+0x88, 'd', balance)
                self.put(editor, 'B', 0)
                self.run_hook(0x28e626, self.w, 0, delta)
                self.assertEqual(self.get(ui+72, 'd'), expected)
                self.put(editor, 'B', 1)
                self.run_hook(0x28e626, self.w, 0, delta)
                self.assertEqual(self.read_string(editor+120), str(int(expected)))
                self.assertEqual(self.get(self.obj+0x88, 'd'), balance)

    def test_purchase_limit_and_wheel_tick_cap(self):
        ui, editor = self.w+0x16d0, self.w+0x10b8
        self.put(ui+16, 'I', 2)
        self.put(ui+0x458, 'B', 1)
        self.put(ui+0x3b8, 'Q', self.w+64)
        self.stub(0x20e00, lambda: self.obj)
        self.stub(0x1eece0, lambda: self.number(price))
        self.stub(0x23d00, lambda: 1)
        self.stub(0x20930, lambda: self.put(self.r('R8'), 'd', self.get(ui+72, 'd')))
        self.stub(0x23c470, lambda: self.number(1e10))
        self.put(self.obj+0x88, 'd', 15)
        self.put(editor+0x210, 'Q', self.ev)
        self.put(self.ev, 'QQ', 0x344690, self.w)
        for price, cash, fee, stock, expected, tick in (
                (.00049, 1000, .06, 245015.25, 245000.25, 200000),
                (1, 11000, .1, 98000, 10000, 10000),
                (99, 5000, 0, 1e8, 50.50505050, 0),
                (100, 1e9, 0, 2565, 2550, 2000),
                (1, 1e6, 0, 14, 0, 0),
                (.5, 2e12, 0, 2e12, 1e12, 1e12)):
            self.put(self.w+64, 'dd', 2, cash)
            self.put(self.w+120, 'd', fee)
            self.put(ui+80, 'd', stock)
            self.put(editor, 'B', 0)
            for site in (0x286d9, 0x297b3):
                self.put(ui+64, 'dd', 100, 77)
                self.run_hook(site, ui)
                self.assertEqual(self.get(ui+64, 'd'), 0)
                self.assertEqual(self.get(ui+72, 'd'), expected)
            self.run_hook(0x28e626, self.w, 0, 1)
            self.assertEqual(self.get(ui+72, 'd'), tick)
            self.put(editor, 'B', 1)
            self.run_hook(0x28e626, self.w, 0, 10000000)
            self.assertEqual(self.read_string(editor+120), str(int(tick)))

    def test_placement_prioritizes_wear_only_with_matching_hardware(self):
        shop, node, vec = self.w+0x7f8, 0x774000, 0x775000
        a, b, other = self.obj, self.obj+512, self.obj+1024
        self.put(shop+8, 'Q', node-64)
        self.put(node-56, 'Q', node)
        self.put(node+32, 'I', 5)
        self.put(node+40, 'QQ', vec, vec+24)
        self.put(vec, 'QQQ', a, b, other)
        for obj, wear, model in ((a, .1, self.src), (b, .7, self.src), (other, .99, self.dst)):
            self.put(obj+32, 'dQ', wear, model)
        self.stub(0xf2630, lambda: a)
        self.stub(0x48310, lambda: self.put(self.r('RCX'), 'Q', self.r('RDX')))
        def check(target):
            for site in (0xb86f2, 0xb7195, 0xb6c65, 0xb6dba):
                self.assertEqual(self.run_hook(site, shop, self.src, 0, 5), target)
            self.run_hook(0x41877, self.w+0xeb8, a, 0)
            self.assertEqual(self.get(self.w+0xeb8), target)
        for kind in (21, 22, 4, 8):
            self.put(self.src+0x230, 'ii', 5, kind)
            check(a if kind==8 else b)
        self.put(self.src+0x234, 'i', 4)
        self.put(a+88, 'QQ', vec+32, vec+40)
        self.put(b+88, 'QQ', vec+40, vec+48)
        self.put(vec+32, 'QQ', a+2048, b+2048)
        self.put(a+2048+32, 'dQ', .95, self.dst)
        self.put(b+2048+32, 'dQ', .98, self.dst)
        check(b)
        self.put(b+2048+40, 'Q', self.dst+0x400)
        check(a)
        self.put(b+2048+32, 'dQ', .1, self.dst)
        check(a)

    def test_supply_is_minted_amount_cached_until_next_sample(self):
        ui, panel = self.w+0x16d0, self.src
        self.put(ui+0x3b8, 'Q', self.w+64)
        self.put(panel, '4i', 10, 20, 800, 600)
        self.put(self.obj+0x88, 'd', 15)
        samples, drawn = [], []
        self.stub(0x71170, lambda: 1)
        def supply():
            samples.append(self.r('RCX'))
            self.number(123456789)
        self.stub(0x1ee110, supply)
        self.stub(0xa3f20, lambda: 220)
        self.stub(0x2984c0, lambda: self.dst)
        self.stub(0x294bf0, lambda: drawn.append(self.read_string(self.r('RDX'))) or self.dst)
        self.stub(0x6b20, lambda: 0)
        self.stub(0x2947e0, lambda: 1)
        self.stub(0x1eece0, lambda: self.number(.00049))
        self.put(self.w+64, 'dd', 1, 490)
        for t in (1000, 1100, 1600, 900):
            self.put(self.w+0x70, 'd', t)
            self.run_hook(0x9c4ce, ui, 0, panel, 0, self.obj, 12)
        self.assertEqual(samples, [self.obj]*3)
        self.assertEqual(drawn, ['Circulating  123,456,789   Available to buy  1,000,000']*4)
        self.put(ui+16, 'I', 2)
        self.put(ui+80, 'd', 245015)
        self.run_hook(0x9c4ce, ui, 0, panel, 0, self.obj, 12)
        self.assertEqual(drawn[-1], 'Circulating  123,456,789   Available to buy  245,000')
        self.put(ui+16, 'I', 3)
        self.run_hook(0x9c4ce, ui, 0, panel, 0, self.obj, 12)
        self.assertEqual(drawn[-1], 'Circulating  123,456,789   Available to buy  1,000,000')

    def test_research_uses_active_jobs_and_individual_speed(self):
        gs, room, people = self.w+64, self.src, self.ev
        self.put(0x400838, 'Q', gs)
        self.put(gs+48, 'd', 1000)
        self.put(gs+0x320, 'QQ', people, people+8)
        self.put(people, 'Q', room)
        self.put(room+0x180, 'QQ', people+8, people+40)
        for i in range(4):
            p = self.obj+512*i
            self.put(people+8*(i+1), 'Q', p)
            self.put(p+0x88, 'I', 152 if i==2 else 151)
            self.put(p+0x108, 'I', 6 if i==3 else 8)
        def measure():
            self.put(self.r('R8'), 'd', 300 if self.r('RCX')==self.obj else 150)
            self.number(0.75)
        self.stub(0x15fb90, measure)
        self.stub(0x194600, lambda: self.r('RDX')+0x100)
        self.run_hook(0x85d2d, self.obj, self.obj+256, self.dst, self.dst+8)
        self.assertAlmostEqual(self.get(self.dst, 'd'), 100)
        self.assertEqual(self.get(0x436604, 'I'), 2)
        self.assertAlmostEqual(self.get(0x436608, 'd'), 1100)
        self.put(self.obj+0x88, 'I', 12)
        self.run_hook(0x85d2d, self.obj, self.obj+256, self.dst, self.dst+8)
        self.assertEqual(self.get(0x436604, 'I'), 1)

    def test_salary_ceiling_in_local_currency(self):
        hr = self.w+0x22d8
        self.put(hr+0xd0, 'B', 1)
        self.put(hr+0xe0, 'B', 1)
        self.put(0x760000+0x1299, 'B', 1)
        self.run_hook(0x28e626, self.w, 0, -1)
        self.assertEqual(self.get(0x436600, 'I'), 100)
        accepted = []
        self.stub(0x1b99c0, lambda: self.number(wage*2))
        self.stub(0x1a5190, lambda: accepted.append(wage))
        for wage in (45, 50, 50.1):
            self.run_hook(0x1a50bb, hr, self.obj)
        self.assertEqual(accepted, [45, 50])

    def test_result_buttons_keep_native_acts_and_ignore_stale_settings(self):
        self.put(0x400838, 'Q', self.w+64)
        self.put(self.w+0xe70, 'f', 0.5)
        self.put(self.w+0x463a, 'B', 1)
        self.stub(0x68cb0, lambda: 1)
        flags = []
        self.stub(0x3c0d0, lambda: flags.append((self.get(self.w+0x4688, 'I'),
                                               self.get(self.w+0x46d0, 'I'))) or 1)
        for i, site in enumerate((0xfaa0d, 0xfaa96, 0xfab64, 0xfac16)):
            self.put(self.obj, 'iiii', i*100, 30, 90, 70)
            self.run_hook(site, self.dst, self.obj, 0, self.w+0x4688+i)
            self.put(self.w+0x4688, 'I', 0)
            self.put(self.ev, 'ii', i*100+50, 50)
            self.run_hook(0x25434, self.w, self.ev, 1)
            self.assertEqual(self.get(self.w+0x46d0, 'I'), 0)
        self.assertEqual(flags, [(1 << (8*i), 1) for i in range(4)])
        self.assertEqual(self.get(self.opt+1, 'B'), 7)

    def test_area_cursor_handles_reverse_selection_without_moving_mouse(self):
        self.put(self.ev+24, 'H', 64)
        self.key(6)
        pos = self.w+0xd78
        self.put(pos, '4i', 6, 9, 1, 1)
        self.run_hook(0x257f5, self.w, self.src, 0)
        self.put(pos, '4i', 3, 2, 1, 1)
        drawn = []
        self.stub(0x995f0, lambda: drawn.append(struct.unpack('<4i', self.cpu.mem_read(pos, 16))) or 1)
        self.run_hook(0x75632, self.w, 0, self.src, 3, 2)
        self.assertEqual(drawn, [(3, 2, 4, 8)])
        self.assertEqual(struct.unpack('<4i', self.cpu.mem_read(pos, 16)), (3, 2, 1, 1))
        self.run_hook(0x257f5, self.w, self.src, 2)
        self.assertEqual(self.get(0x436708, 'I'), 0)

    def test_fill_empty_cabinets(self):
        self._check_fill('empty')

    def test_top_up_partial_only(self):
        self._check_fill('partial')

    def test_top_up_mixed_room(self):
        self._check_fill('all')

    def test_top_up_existing_shelf(self):
        self._check_fill('shelf')

    def test_fill_confirmation_off_floor(self):
        self._check_fill('off_floor')

    def test_fill_miners_need_intermediate_shelves(self):
        self._check_fill('miners')

    def test_fill_invalid_room_does_not_spend(self):
        self._check_fill('gone')

    def _check_fill(self, mode):
        # Two empty cabinets, one partially filled and one in another room.
        w, pos, vec = self.w, self.ev+256, 0x770000
        rack, asic, fpga, shelf = (self.dst+i*1024 for i in range(4))
        self.cpu.mem_map(0x900000, 0x200000)
        self.put(w+0x360, 'QQ', vec, vec+16)
        self.put(vec, 'QQ', self.src, self.src+1024)
        self.put(self.src+0x148, 'QQ', vec+32, vec+56)
        self.put(self.src+1024+0x148, 'QQ', vec+56, vec+64)
        for i in range(4):
            obj = self.obj+512*i
            self.put(vec+32+i*8, 'Q', obj)
            self.put(obj+0x28, 'Q', rack)
            self.put(obj+0x50, '4h', 2*i, 4, 0, i)
        self.put(self.obj+1024+0x58, 'QQ', vec+128, vec+136)
        for i in range(5):
            item = self.obj+4096+512*i
            self.put(vec+128+8*i, 'Q', item)
            self.put(item+32, 'dQ', .71, shelf if i==2 else asic)
            self.put(item+80, '4h', int(i%3==1)*12, 0, (0, 0, 8, 9, 9)[i], 2)
        original = self.cpu.mem_read(self.obj+4096, 5*512)
        for d, kind, height in [(rack, 5, 17), (asic, 21, 8), (fpga, 22, 8), (shelf, 0, 1)]:
            self.put(d, '3i', 24 if d in (rack, shelf) else 12, 12, height)
            self.put(d+0x234, 'i', kind)

        def inventory(offset, head, defs):
            self.put(w+offset, 'Q', head)
            self.put(head+8, 'Q', head+64)
            self.put(head+104, 'QQ', head+256, head+256+8*len(defs))
            for i, d in enumerate(defs):
                item = head+512*(i+1)
                self.put(head+256+i*8, 'Q', item)
                self.put(item+0x20, 'dQ', .1*i, d)
                name = {asic: b'BTC-01', fpga: b'FPGA 2', shelf: b'Shelf'}[d]
                self.put(item+0x30, '16sQQ', name, len(name), 15)

        shop, garage = 0x780000, 0x790000
        inventory(0x420, shop, [asic, fpga, shelf])
        inventory(0x800, garage, [fpga, fpga, shelf, asic])
        self.stub(0x169100, lambda: {b'rack2x1x45U': rack, b'shelf2x1': shelf}[
            bytes(self.cpu.mem_read(self.r('RDX'), self.get(self.r('RDX')+16)))])
        self.stub(0x2ebdbc, lambda: 0x900000 if self.r('RCX')>512 else 0x7a0000+512*len(debits))
        self.stub(0x6b20, lambda: None)

        def space():
            parent, result, model = self.r('RCX'), self.r('RDX'), self.r('R8')
            slot = (self.get(parent+96)-self.get(parent+88))//8
            if mode == 'miners':
                # The native slot finder rejects direct placement over type 6
                # even for the shelf. Only a shelf can support the next row.
                level, col = divmod(slot, 3)
                self.put(result, 'Bx3hQ', slot < 14 and col != 2 and model == asic,
                         12*col, 0, level*9, parent)
                return result
            # A device and a shelf can both fit above the first pair.
            if model == shelf:
                self.assertEqual(slot, 2)
            self.put(result, 'Bx3hQ', slot < 5, int(slot%3 == 1)*12, 0, (0, 0, 8, 9, 9, 0)[slot], parent)
            return result

        self.stub(0x19cae0, space)
        self.stub(0x1a3810, lambda: int(self.r('EDX') in (8, 17, 26, 35) if mode == 'miners' else self.r('EDX') in (8, 9)))
        money, debits, placed, labels = 1., [], [], []

        def floating(x):
            self.r('XMM0', int.from_bytes(struct.pack('d', x), 'little'))

        self.stub(0x19e160, lambda: floating(2. if self.get(self.r('RCX')+40)==shelf else 10.))
        self.stub(0x1b99c0, lambda: self.r('XMM0', self.r('XMM1')))
        self.stub(0x1b9bf0, lambda: floating(money))
        self.stub(0xba10, lambda: self.put(self.r('RCX')+40, 'Q', self.get(self.r('RDX')+40)))
        for address in (0x1a12d0, 0xf1cf0, 0x48310, 0x29cfe0, 0x292630, 0x2c8211, 0x2947e0):
            self.stub(address, lambda: None)
        self.stub(0xaef40, lambda: debits.append(struct.unpack('d', struct.pack('Q', self.r('XMM1') & ((1<<64)-1)))[0]))

        def place():
            item, p = self.get(self.r('R8')), self.r('R9')
            self.assertEqual(self.r('RDX'), self.src)
            placed.append((item, self.get(item+40), self.get(p+8),
                           struct.unpack('<3h', self.cpu.mem_read(p+2, 6)), self.get(item+86, 'h')))

        self.stub(0xc5c30, place)
        self.put(0x760000+0x11e0, 'Q', 0x765000)
        self.put(0x765018, 'Q', 1)
        self.put(0x765030, 'ii', 800, 600)
        self.stub(0x2984c0, lambda: 1)

        def label():
            s = self.r('RDX')
            labels.append(bytes(self.cpu.mem_read(self.get(s), self.get(s+16))).decode())
            return 0x766000

        self.stub(0x294bf0, label)

        def draw():
            labels.clear()
            self.run_hook(0x69fdc, w, pos, 0)

        def start():
            self.put(self.ev+24, 'H', 64)
            self.key(9)
            self.run_hook(0x257f5, w, self.src, 0)
            draw()

        def click(x=500, y=430):
            self.put(pos, 'ii', x, y)
            self.run_hook(0xc475b, w, pos, 1)

        partial = self.obj+1024
        if mode in ('miners', 'gone', 'off_floor'):
            money = 500.
            self.put(self.src+0x150, 'Q', vec+40)
            self.put(rack+8, 'i', 45 if mode == 'miners' else 17)
            self.put(asic+0x2b4, 'i', 6)
            self.put(shelf+0x2b4, 'i', 5)
            start()
            self.assertIn('Cabinets to fill · 1', labels)
            if mode == 'gone':
                self.put(w+0x368, 'Q', vec)
                click()
                self.assertFalse(placed or debits)
                return
            if mode == 'off_floor':
                # The game invalidates the tile cursor as the mouse moves
                # over the dialog. The room and its contents are unchanged.
                self.stub(0x1cc300, lambda: 0)
            click()
            self.assertFalse(self.get(0x436800))
            levels = 5 if mode == 'miners' else 2
            self.assertEqual([p[1] for p in placed], [asic, asic, shelf]*(levels-1)+[asic, asic])
            self.assertEqual([p[3][2] for p in placed], [9*(i//3)+8*(i%3==2) for i in range(3*levels-1)])
            self.assertEqual(sum(debits), -(10.*(2*levels-1)+2.*(levels-2)))
            return
        if mode == 'shelf':
            # No empty cabinets. A shelf is already in place, and the room
            # defaults to Partial. Both missing FPGA units are in storage.
            self.put(self.src+0x148, 'Q', vec+48)
            self.put(partial+96, 'Q', vec+152)
            start()
            click(585, 250)
            draw()
            self.assertIn('Cabinets to fill · 1', labels)
            self.assertIn('Fill', labels)
            click()
            self.assertEqual([p[1] for p in placed], [fpga, fpga])
            self.assertEqual([p[3] for p in placed], [(0, 0, 9), (12, 0, 9)])
            self.assertFalse(debits)
            self.assertEqual(original, self.cpu.mem_read(self.obj+4096, 5*512))
            return
        if mode in ('partial', 'all'):
            money = 500.
            start()
            click(585, 250)
            draw()
            click(400 if mode == 'partial' else 540, 190)
            draw()
            n = 1 if mode == 'partial' else 3
            self.assertIn(f'Cabinets to fill · {n}', labels)
            if mode == 'partial':
                # Another ASIC appeared on the bottom level since preview.
                self.put(partial+96, 'Q', vec+144)
                click()
                draw()
                self.assertIn('Quote updated', labels)
                self.assertFalse(placed or debits)
                click()
                self.assertEqual([p[1] for p in placed], [shelf, fpga, fpga])
                self.assertFalse(debits)
            else:
                click()
                self.assertEqual(len(placed), 14)
                self.assertEqual(sum(debits), -94.)
                self.assertEqual(placed[-4][3], (12, 0, 0))
            self.assertTrue(all(p[2]==partial and p[4]==2 for p in placed[-3:]))
            self.assertEqual([p[3] for p in placed[-3:]], [(0, 0, 8), (0, 0, 9), (12, 0, 9)])
            self.assertEqual(original, self.cpu.mem_read(self.obj+4096, 5*512))
            return

        start()
        self.assertIn('BTC-01', labels)
        self.assertIn('Insufficient funds', labels)
        click()
        self.key(41)
        self.assertFalse(self.get(0x436800))
        money = 500.
        start()
        click(585, 250)
        draw()
        self.assertIn('FPGA 2', labels)
        self.assertIn('62', labels)
        # A shelf disappears before confirmation. Require a second click.
        self.put(garage+112, 'Q', garage+272)
        click()
        draw()
        self.assertIn('Quote updated', labels)
        self.assertIn('64', labels)
        self.assertFalse(placed or debits)
        click()
        self.assertEqual(sum(debits), -64.)
        self.assertEqual([p[0] for p in placed[:2]], [garage+1024, garage+512])
        self.assertEqual([p[1] for p in placed], [fpga, fpga, shelf, fpga, fpga]*2)
        for i in (0, 1):
            part = placed[i*5:i*5+5]
            self.assertTrue(all(p[2]==self.obj+i*512 and p[4]==i for p in part))
            self.assertEqual(part[4][3], (0, 12, 9) if i else (12, 0, 9))
        self.assertFalse(self.get(0x436800))

    def test_planner_clipboard(self):
        clip, text, vec = 0x436700, 0x770000, 0x77a000
        self.cpu.mem_map(0x900000, 0x900000)
        heap = [0x900000]
        def allocate():
            offset = heap[0]
            heap[0] += (self.r("RCX")+15) & ~15
            return offset
        self.stub(0x2ebdbc, allocate)
        # Mock the user32/kernel32 services, never touch the tester's clipboard.
        dll = {}
        sequence = [1]
        capacity = [0]
        closed = []
        for i, (name, fn) in enumerate({
            'GetClipboardSequenceNumber': lambda: sequence[0],
            'OpenClipboard': lambda: 1, 'CloseClipboard': lambda: closed.append(1),
            'GetClipboardData': lambda: text if self.r('ECX') == 13 else 0,
            'GlobalSize': lambda: capacity[0], 'GlobalLock': lambda: text,
            'GlobalUnlock': lambda: 1
        }.items()):
            dll[name.encode()] = 0x500080 + 16*i
            self.stub(dll[name.encode()], fn)
        self.stub(0x500020, lambda: dll[bytes(self.cpu.mem_read(self.r('RDX'), 40)).split(b'\0')[0]])
        self.put(self.w+0x30, 'Q', 0x760000)

        def publish(body, valid=True):
            sequence[0] += 1
            h = 2166136261
            for b in body.encode():
                h = ((h ^ b)*16777619) & 0xffffffff
            data = (body + (f':{h:08x}' if valid else ':invalid') + '\0').encode('utf-16le')
            capacity[0] = len(data)
            self.cpu.mem_write(text, data)

        def step(scan=0, action=0, shift=False):
            self.put(self.ev+24, 'H', (65 if shift else 64) if scan else 0)
            if scan:
                self.key(scan)
            self.run_hook(0x257f5, self.w, self.src, action)
            return self.get(clip+8, 'i')

        for bad in ('CMTS-PLAN/1:101001:4', 'CMTS-PLAN/1:003001:.0.',
                    'CMTS-PLAN/1:002002:.10-', 'CMTS-PLAN/1:002001:..',
                    'CMTS-PLAN/1:002001:4-', 'CMTS-PLAN/1:002001:.3'):
            publish(bad)
            self.assertEqual(step(25), 0)
        code = 'CMTS-PLAN/1:004002:0-14..-.'
        publish(code, False)
        self.assertEqual(step(25), 0)
        publish(code)
        self.assertEqual(step(25), 3)
        self.assertEqual(len(closed), 8)
        self.assertEqual(step(action=1), 3)  # No cabinet under cursor.
        self.assertEqual(step(action=2), 0)
        self.assertEqual(step(25), 3)

        rack, ac, chip = self.dst, self.dst+0x500, self.dst+0xa00
        child = self.obj+0x200
        self.put(self.src+0x198, 'Q', self.obj)
        self.put(self.src+0x148, 'QQ', vec, vec+8)
        self.put(vec, 'QQ', self.obj, child)
        self.put(self.obj+0x28, 'Q', rack)
        self.put(self.obj+0x50, '4hQQ', 12, 7, 0, 3, vec+8, vec+16)
        self.put(child+0x28, 'Q', chip)
        self.put(child+0x50, '4h', 0, 1, 8, 3)
        def lookup():
            s = self.r('RDX')
            return {b'rack2x1x45U': rack, b'ac': ac}[bytes(self.cpu.mem_read(s, self.get(s+16)))]
        self.stub(0x169100, lookup)
        self.stub(0x169730, lambda: 1 + int(self.r('RCX') == rack and not self.r('EDX') & 1))
        self.stub(0x16d240, lambda: 1 + int(self.r('RCX') == rack and self.r('EDX') & 1))
        shop = vec+256
        self.put(self.w+0x420, 'Q', shop)
        self.put(shop+8, 'Q', shop+32)
        self.put(shop+32+0x28, 'QQ', shop+128, shop+152)
        for i, d in enumerate([rack, chip, ac]):
            item = shop+256+512*i
            self.put(shop+128+8*i, 'Q', item)
            self.put(item+0x28, 'Q', d)
        def price():
            self.r('XMM0', int.from_bytes(struct.pack('<d', 50.), 'little'))
        self.stub(0x19e160, price)
        self.stub(0x1b99c0, price)
        self.assertEqual(step(action=1), 2)
        parts = self.get(clip)
        self.assertEqual(self.get(clip+16, 'i'), 5)
        self.assertEqual(self.get(clip+40, 'i'), 5)
        self.assertEqual(self.get(clip+56, 'd'), 250.)
        self.assertEqual([self.get(parts+56*i) for i in range(5)], [rack, chip, rack, chip, ac])
        for i in [0, 2]:
            self.assertEqual(self.get(parts+56*i+40, 'h'), 1+i//2)
            self.assertEqual(self.get(parts+56*(i+1)+24, 'i'), i)
            self.assertEqual(self.get(parts+56*(i+1)+32), self.get(child+0x50))
        initial = bytes(self.cpu.mem_read(parts, 5*56))
        for _ in range(4):
            self.assertEqual(step(21), 2)
        self.assertEqual(bytes(self.cpu.mem_read(parts, 5*56)), initial)
        # Placement still goes through the normal validation and purchase path.
        self.put(self.src+0x20, 'ii', 40, 40)
        self.put(self.w+0xd78, '4i', 6, 9, 1, 1)
        turns, slots, orders, placed = [], [], [], []
        self.stub(0x189bf0, lambda: 0)
        self.stub(0xeabf0, lambda: 0x790000)
        def validate():
            turns.append(self.get(self.w+0xed0, 'i'))
            self.put(self.r('RDX'), 'B7xQ', 1, 0)
        self.stub(0xb0290, validate)
        self.stub(0x6b20, lambda: 0)
        funds = [0.]
        self.stub(0x1b9bf0, lambda: self.r('XMM0', int.from_bytes(struct.pack('<d', funds[0]), 'little')))
        for address in [0xba10, 0x1a12d0, 0xf1cf0, 0xf6070, 0x29cfe0]:
            self.stub(address, lambda: 0)
        self.stub(0xaef40, lambda: orders.append(self.r('XMM1') & ((1 << 64)-1)))
        self.stub(0x1a13d0, lambda: slots.append(self.get(self.r('RDX')+0x50)))
        self.stub(0x48310, lambda: self.put(self.w+0xed0, 'i', self.get(self.r('RDX')+0x56, 'h')))
        self.stub(0x44560, lambda: self.put(self.w+0xed0, 'i', (self.get(self.w+0xed0, 'i')+1)%4))
        self.stub(0xc5c30, lambda: placed.append(struct.unpack('<iii', self.cpu.mem_read(self.w+0xec8, 12))))
        self.assertEqual(step(action=1), 2)
        self.assertEqual(turns, [0, 1, 0])
        self.assertFalse(orders)
        self.assertFalse(placed)
        funds[0] = 250.
        self.assertEqual(step(action=1), 0)
        self.assertEqual(slots, [self.get(child+0x50)]*2)
        self.assertEqual(len(orders), 5)
        self.assertEqual(placed, [(9, 6, 0), (9, 8, 1), (9, 9, 0)])
        self.assertEqual(step(25), 2)
        self.assertEqual(step(action=2), 0)
        self.assertEqual(step(25), 2)  # Repeat without choosing again.
        self.assertEqual(step(25, shift=True), 3)
        self.assertEqual(step(action=2), 0)
        publish('CMTS-PLAN/1:001001:4')
        self.assertEqual(step(25), 2)
        self.assertEqual(self.get(clip+16, 'i'), 1)
        self.assertEqual(self.get(parts), ac)
        # A later in-game copy takes priority over the unchanged Windows plan.
        self.put(self.w+0xd78, '4i', 12, 7, 1, 1)
        self.assertEqual(step(6), 1)
        self.put(self.w+0xd78, '4i', 12, 8, 1, 1)
        self.assertEqual(step(action=1), 0)
        self.assertEqual(step(25), 2)
        self.assertEqual(self.get(clip+16, 'i'), 2)
        self.assertEqual(self.get(parts), rack)
        self.assertEqual(step(25, shift=True), 2)
        self.assertEqual(self.get(parts), ac)
        publish('ordinary text')
        self.assertEqual(step(25), 2)
        self.assertEqual(self.get(parts), ac)
        self.assertEqual(step(25, shift=True), 0)
        self.assertEqual(step(25), 2)


        # Ctrl+V above the garage never passes through the floor cursor.
        # An occupied cabinet and a stack of empty ones share the same model.
        native = []
        self.stub(0x41400, lambda: native.append(self.r('R8D')) or 7)
        def storage(action=0, scan=0, shift=False):
            if scan:
                self.put(self.ev+24, 'H', 65 if shift else 64)
                self.key(scan)
            return self.run_hook(0x25778, self.w, self.ev, action) & 255

        head, node, stored = 0x7a0000, 0x7a0080, 0x7a0100
        empty, other = self.obj+0x400, self.obj+0x600
        self.put(self.src+0x148, 'QQ', 0, 0)
        self.put(self.src+0x198, 'Q', 0)
        self.put(self.w+0x800, 'Q', head)
        self.put(head+8, 'Q', node)
        self.put(node+0x28, 'QQ', stored, stored+24)
        self.put(stored, 'QQQ', empty, self.obj, other)
        self.put(empty+0x28, 'Q', rack)
        self.put(other+0x28, 'Q', ac)
        self.put(self.w+0x8b0, 'i', -1)
        self.put(self.w+0xba0, 'Q', self.obj)
        before = bytes(self.cpu.mem_read(self.obj, 0x800))
        publish(code)
        self.assertEqual(storage(scan=25), 7)
        self.assertEqual(self.get(clip+8, 'i'), 3)
        self.assertEqual(self.get(clip+12, 'i'), 0)
        self.put(self.w+0x8b0, 'i', 0)
        self.assertEqual(storage(1), 7)  # Garage close button still works.
        self.put(self.w+0x8b0, 'i', -1)
        self.put(self.w+0xba0, 'Q', 0)
        self.assertEqual(storage(1), 7)  # Categories and empty background.
        for invalid in [other, 0xdeadbeef]:
            self.put(self.w+0xba0, 'Q', invalid)
            self.assertEqual(storage(1), 1)
            self.assertEqual(self.get(clip+8, 'i'), 3)
        self.put(self.w+0xba0, 'Q', self.obj)
        self.assertEqual(storage(1), 1)
        self.assertEqual(native, [0, 1, 1])
        self.assertEqual(self.get(clip+8, 'i'), 2)
        self.assertEqual(self.get(clip+16, 'i'), 5)
        self.assertEqual(self.get(parts+8), self.obj)
        self.assertEqual(self.get(parts+2*56+8), empty)
        self.assertEqual(self.get(parts+4*56+8), other)
        self.assertEqual(self.get(parts+3*56+32), self.get(child+0x50))
        self.assertEqual(self.get(clip+40, 'i'), 1)  # Just the second chip.
        self.assertEqual(self.get(clip+56, 'd'), 50.)
        self.assertEqual(self.get(self.w+0xeb8), 0)
        self.assertEqual(step(action=2), 0)
        self.assertEqual(storage(scan=25, shift=True), 7)
        self.put(self.w+0xba0, 'Q', empty)
        self.assertEqual(storage(1), 1)
        self.assertEqual(self.get(clip+16, 'i'), 3)
        self.assertEqual(self.get(parts+8), empty)
        self.assertEqual(self.get(parts+56+8), 0)
        self.assertEqual(step(action=2), 0)
        self.assertEqual(step(25, shift=True), 3)
        self.assertEqual(storage(2), 1)
        self.assertEqual(self.get(clip+8, 'i'), 0)
        self.assertEqual(storage(1), 7)  # Normal item pickup after cancellation.
        self.assertEqual(len(orders), 5)
        self.assertEqual(bytes(self.cpu.mem_read(self.obj, 0x800)), before)

        # Ctrl+Alt+V builds leaf cabinets even with a populated cabinet under
        # the pointer. Reuse only the empty one and the AC from the garage.
        def direct(where, mod=0x140):
            self.put(self.ev+24, 'H', mod)
            self.assertEqual(self.key(25), 0)
            where()
            return self.get(clip+8, 'i')

        self.put(self.w+0xba0, 'Q', self.obj)
        self.assertEqual(direct(storage), 2)
        self.assertEqual(self.get(clip+16, 'i'), 3)
        self.assertEqual([self.get(parts+i*56) for i in range(3)], [rack, rack, ac])
        self.assertEqual([self.get(parts+i*56+8) for i in range(3)], [empty, 0, other])
        self.assertEqual(self.get(clip+40, 'i'), 1)
        self.assertEqual(bytes(self.cpu.mem_read(self.obj, 0x800)), before)
        self.assertEqual(step(action=2), 0)

        # No room sample and no garage. Enter uses the pending layout.
        self.put(self.w+0x800, 'Q', 0)
        self.assertEqual(step(25, shift=True), 3)
        self.put(self.ev+24, 'H', 0)
        self.assertEqual(self.key(40), 0)
        storage()
        self.assertEqual(self.get(clip+8, 'i'), 2)
        self.assertEqual(self.get(clip+40, 'i'), 3)
        self.assertEqual(self.get(clip+56, 'd'), 150.)
        self.assertEqual(step(action=2), 0)
        self.assertEqual(self.key(40), 42)  # Normal Enter outside the prompt.
        self.assertEqual(len(orders), 5)

        # Import all four orientations using right Ctrl and right Alt.
        publish('CMTS-PLAN/1:005002:0-1.32--4-')
        self.assertEqual(direct(step, 0x280), 2)
        self.assertEqual(self.get(clip+16, 'i'), 5)
        self.assertEqual(self.get(clip+40, 'i'), 5)
        self.assertEqual(self.get(clip+56, 'd'), 250.)
        self.assertEqual([self.get(parts+i*56+38, 'h') for i in range(5)], [0, 1, 3, 2, 0])
        initial = bytes(self.cpu.mem_read(parts, 5*56))
        for _ in range(4):
            self.assertEqual(step(21), 2)
        self.assertEqual(bytes(self.cpu.mem_read(parts, 5*56)), initial)
        self.assertEqual(step(action=2), 0)
        self.assertEqual(step(25), 2)
        funds[0] = 249.
        self.assertEqual(step(action=1), 2)
        self.assertEqual(len(orders), 5)
        funds[0] = 250.
        self.assertEqual(step(action=1), 0)
        self.assertEqual(len(orders), 10)
        self.assertEqual(len(slots), 2)  # No new child attachments.
        self.assertEqual([turn for _, _, turn in placed[3:]], [0, 1, 3, 2, 0])
        self.assertEqual(bytes(self.cpu.mem_read(self.obj, 0x800)), before)
        publish('ordinary text')
        self.assertEqual(direct(step), 0)
        self.assertEqual(len(orders), 10)

    def test_selection_uses_both_halves_of_racks(self):
        pos, clip, vec = self.w+0xd78, 0x436700, 0x770000
        self.put(self.ev+24, 'H', 64)
        self.put(self.src+0x148, 'QQ', vec, vec+64)
        for n in range(8):
            rack = self.obj+n*512
            self.put(vec+n*8, 'Q', rack)
            self.put(rack+0x28, 'Q', self.dst)
            self.put(rack+0x50, '4h', 2+n%2, 1+2*(n//2), 0, 0)
        self.stub(0x169730, lambda: 1)
        self.stub(0x16d240, lambda: 2)
        self.stub(0x2ebdbc, lambda: 0x790000 if self.r('RCX')>300000 else 0x780000)
        drawn = []
        self.stub(0x995f0, lambda: drawn.append(struct.unpack('<4i', self.cpu.mem_read(pos, 16))) or 1)
        def hit(x, y):
            self.put(pos, '4i', x, y-(y-1)%2, 1, 2)
            self.put(self.w+0xec8, 'ii', y, x)
        for first, last in (((2, 1), (3, 8)), ((3, 8), (2, 1)),
                            ((2, 8), (3, 1)), ((3, 1), (2, 8))):
            hit(*first)
            self.key(6)
            self.run_hook(0x257f5, self.w, self.src, 0)
            hit(*last)
            saved = bytes(self.cpu.mem_read(pos, 16))
            self.run_hook(0x75632, self.w, 0, self.src, 3, 8)
            self.assertEqual(drawn[-1], (2, 1, 2, 8))
            self.assertEqual(bytes(self.cpu.mem_read(pos, 16)), saved)
            self.run_hook(0x257f5, self.w, self.src, 1)
            self.assertEqual(struct.unpack('<3i', self.cpu.mem_read(clip+28, 12)), (2, 8, 8))
        # An intentional partial selection must not include a cut rack.
        hit(2, 1)
        self.key(6)
        self.run_hook(0x257f5, self.w, self.src, 0)
        hit(3, 7)
        self.key(6)
        self.run_hook(0x257f5, self.w, self.src, 0)
        self.assertEqual(struct.unpack('<3i', self.cpu.mem_read(clip+28, 12)), (2, 7, 6))

    def test_preview_draws_translucent_assemblies_in_depth_order(self):
        clip, parts, camera = 0x436700, 0x770000, self.src
        self.put(clip, 'Q8i', parts, 2, 0, 3, 0, 0, 5, 3, 2)
        for i, (parent, end, x, y, facing) in enumerate([
                (-1, 2, 3, 2, 1), (0, 2, 7, 3, 2), (-1, 3, 0, 1, 3)]):
            self.put(parts+56*i, 'QQQii4h', self.obj, self.dst, 0, parent, end, x, y, 0, facing)
        self.put(self.w+0xd78, '4i', 5, 2, 1, 1)
        self.put(self.w+0x10a8, 'B', 1)
        self.put(camera+0x90, 'Q', 77)
        self.r('R12', camera)
        self.stub(0x169730, lambda: 1)
        self.stub(0x16d240, lambda: 1)
        allocations, draws = [], []
        self.stub(0x2ebdbc, lambda: allocations.append(self.r('RCX')) or 0x810000)
        def target():
            self.assertEqual(self.r('R8'), camera)
            self.put(self.r('RDX'), '4i', self.r('R9D')*48,
                     self.get(self.r('RSP')+40, 'i')*24, 48, 23)
        def draw():
            self.assertEqual(self.r('RDX'), camera)
            self.assertEqual(self.get(self.w+0x10a8, 'B'), 0)
            self.put(camera+0x90, 'Q', 0)
            obj, sp = self.r('R8'), self.r('RSP')
            self.assertNotEqual(obj, self.dst)
            self.assertEqual(self.get(obj+40), self.obj)
            draws.append((self.r('R9') & 0xffffffff, self.r('R9') >> 32,
                          self.get(sp+40, 'i'), self.get(sp+48, 'I') >> 24,
                          (self.get(obj+96)-self.get(obj+88))//8))
        self.stub(0xb7f70, target)
        self.stub(0x83a20, draw)
        for frame in range(2):
            draws.clear()
            self.assertEqual(self.run_hook(0x76176, self.w+64) & 255, 1)
            self.assertEqual(draws, [(264, 84, 3, 148, 0), (408, 108, 1, 148, 1)])
            self.assertEqual(self.get(camera+0x90), 77)
            self.assertEqual(self.get(self.w+0x10a8, 'B'), 1)
        self.assertEqual(len(allocations), 1)
        self.put(clip+8, 'I', 0)
        draws.clear()
        self.run_hook(0x76176, self.w+64)
        self.assertFalse(draws)

    def test_preview_turns_whole_footprints_and_preserves_local_slots(self):
        clip, parts = 0x436700, 0x770000
        self.put(clip, 'Q8i', parts, 2, 0, 3, 0, 0, 5, 3, 2)
        # Two roots with an asymmetric margin and an embedded component.
        for i, (parent, end, x, y, turn) in enumerate([
                (-1, 2, 1, 0, 0), (0, 2, 7, 3, 2), (-1, 3, 4, 1, 1)]):
            self.put(parts+56*i, 'Q16xii4h', self.obj, parent, end, x, y, 0, turn)
        self.stub(0x169730, lambda: 1 if self.r('EDX') & 1 else 2)
        def shape():
            return (struct.unpack('<ii', self.cpu.mem_read(clip+28, 8)),
                    *(struct.unpack('<hh', self.cpu.mem_read(parts+56*i+32, 4)) for i in (0, 2)))
        def press(scan, repeat=0):
            self.key(scan, repeat=repeat)
            self.run_hook(0x257f5, self.w, self.src, 0)
        original = bytes(self.cpu.mem_read(parts, 168))
        initial = shape()
        self.put(self.opt+1, 'B', 5)
        press(21)
        self.put(self.opt+1, 'B', 7)
        press(21, repeat=1)
        self.assertEqual(shape(), initial)
        press(21)
        self.assertEqual(shape(), ((3, 5), (0, 2), (1, 0)))
        self.put(self.opt+57, 'B', 8)  # Rotate rebound to E
        press(21)
        self.assertEqual(self.get(clip+88, 'i'), 1)
        press(8)
        self.assertEqual(shape(), ((5, 3), (2, 2), (0, 0)))
        press(8)
        self.assertEqual(shape(), ((3, 5), (2, 1), (0, 4)))
        press(8)
        self.assertEqual(shape(), initial)
        self.assertEqual(self.get(clip+88, 'i'), 0)
        self.assertEqual(bytes(self.cpu.mem_read(parts, 168)), original)

    def test_staff_selection_and_founder(self):
        menu, item, fn, vec = self.w+0xfb8, 0x770000, 0x771000, 0x772000
        self.put(self.w+0x360, 'QQ', vec, vec+16)
        self.put(vec, 'QQ', self.src, self.dst)
        self.put(self.src+0x180, 'QQ', vec+16, vec+40)
        self.put(vec+16, 'QQQ', 0x781000, 0x782000, 0x783000)
        self.put(0x781000, 'I', 1)
        self.put(0x783000, 'I', 3)
        self.put(item+0x100, 'Q', fn)
        self.put(fn, 'QQ', 0x352e38, self.src)
        self.put(menu, 'QQ', 0x790000, 0x790000)
        moved = []

        def append():
            entry = self.get(menu+8)
            self.cpu.mem_write(entry, bytes(self.cpu.mem_read(item, 0x168)))
            self.put(menu+8, 'Q', entry+0x168)

        def choose():
            self.put(menu+8, 'Q', self.get(menu)+0x168)
            self.put(fn, 'QQQ', 0x352cb0, self.dst, self.r('RDX'))

        self.stub(0x1ba7a0, lambda: self.src)
        self.stub(0xaed70, append)
        self.stub(0x21070, lambda: self.get(menu)+0x168*self.r('EDX'))
        self.stub(0xcb110, choose)
        self.stub(0xae320, lambda: moved.append((self.get(self.r('RCX')+8), self.get(self.r('RCX')+16))))
        self.stub(0x1e7b0, lambda: 1)
        self.run_hook(0xcaf1c, menu, item)
        self.assertEqual(self.get(menu+8), self.get(menu)+2*0x168)
        self.assertEqual(self.run_hook(0x2ad14, menu, 0), self.get(menu))
        self.assertEqual(self.run_hook(0x2ad14, menu, 1), 0)
        self.assertEqual(moved, [])
        self.assertEqual(self.run_hook(0x2ad14, menu, 0), 0)
        self.assertEqual(moved, [(self.dst, 0x783000), (self.dst, 0x781000)])

    def mock_preferences(self, initial=b''):
        stream = 0x790000
        self.saved = initial
        self.cpu.mem_write(0x791000, b'C:\\mock\\\0')
        for iat, result in [(0x33e4e8, 0x791000), (0x33e518, 0),
                            (0x33e4b8, stream), (0x33e508, 0)]:
            self.put(iat, 'Q', iat+0x10000)
            self.stub(iat+0x10000, lambda result=result: result)
        self.put(stream+16, 'QQ', 0x792000, 0x792010)

        def read():
            self.assertEqual(self.r('R8'), 1)
            data = self.saved[:self.r('R9')]
            if data:
                self.cpu.mem_write(self.r('RDX'), data)
            return len(data)

        def write():
            self.assertEqual(self.r('R8'), 1)
            self.saved = bytes(self.cpu.mem_read(self.r('RDX'), self.r('R9')))
            return len(self.saved)

        self.stub(0x792000, read)
        self.stub(0x792010, write)

    def setup_keyboard(self):
        self.menu, self.vec = 0x7a0000, 0x7b0000
        self.labels = {}
        self.put(self.menu+0x2cc, 'I', 0x434d)
        self.put(self.vec, 'QQ', self.vec+64, self.vec+128)
        self.put(0x7c0000+6*0x400, 'I', 0x434e)
        for i in range(8):
            self.put(self.vec+64+8*i, 'Q', 0x7c0000+i*0x400)

        def update():
            i = (self.r('RCX')-0x1b8-0x7c0000)//0x400
            self.labels[i] = self.read_string(self.r('RDX'))

        self.stub(0x265890, lambda: 0x7c0000+self.get(self.menu+0x2d0, 'I')*0x400)
        self.stub(0xf11e0, lambda: self.vec)
        self.stub(0x295d00, update)
        self.stub(0x6b20, lambda: 0)

    def read_string(self, addr):
        p = self.get(addr) if self.get(addr+24) >= 16 else addr
        return bytes(self.cpu.mem_read(p, self.get(addr+16))).decode('utf-8')

    def capture(self, i, scan, repeat=0):
        self.put(self.menu+0x2d0, 'I', i)
        self.put(self.menu+0x260, 'B', 1)
        self.put(self.ev+13, 'BxxII', repeat, scan, 27 if scan == 41 else 999)
        self.r('R14', self.ev)
        self.assertEqual(self.run_hook(0x26e6e9, self.menu), 0)
        self.assertEqual(self.get(self.menu+0x260, 'B'), repeat)

    def test_rebind_six_keys_restart_and_release_original_shortcuts(self):
        self.setup_keyboard()
        self.mock_preferences(struct.pack('<I', 0x434d5407))
        self.put(self.opt, 'I', 0)
        self.assertEqual(self.key(20), 0)
        self.assertEqual(self.get(self.opt+1, 'B'), 7)
        scans = (8, 9, 82, 80, 81, 79)
        for i, scan in enumerate(scans):
            self.capture(i, scan)
        self.assertEqual(list(self.labels.values()), ['E', 'F', 'Up', 'Left', 'Down', 'Right'])
        self.assertEqual(self.saved, struct.pack('<I6B6B', 0x434d5407, *scans, 0, 0, 71, 1, 0, 0))
        self.cpu.mem_write(self.opt, bytes(80))
        native = []
        self.stub(0xc44b0, lambda: native.append(self.r('EDX')))
        for sc in (20, 21, 26, 4, 22, 7, *scans):
            self.r('RBP', self.ev)
            self.put(self.ev+16, 'I', sc)
            self.run_hook(0x28e31f, self.w, sc)
            self.assertEqual(self.key(sc), 0 if sc in scans else 42)
            self.key(sc, up=True)
        self.assertEqual(native, [20, 21, 26, 4, 22, 7])
        self.assertEqual(self.get(self.opt+2, 'B'), 3)
        for i, sc in enumerate(scans[2:]):
            self.key(sc)
            self.assertEqual(self.get(self.opt+3, 'B'), 1 << i)
            self.key(sc, up=True)
            self.assertEqual(self.get(self.opt+3, 'B'), 0)

    def test_restore_defaults(self):
        self.setup_keyboard()
        self.mock_preferences()
        self.put(self.opt+1, 'B', 5)
        for site, mouse in ((0x25e23d, 1), (0x26e449, 0), (0x26f1cc, 0)):
            for i, scan in enumerate((8, 9, 82, 80, 81, 79)):
                self.capture(i, scan)
            self.put(self.menu+0x2d0, 'I', 6)
            self.put(self.opt+2, 'BB', 3, 15)
            self.run_hook(site, self.menu, mouse)
            self.assertEqual(self.labels, dict(enumerate('QRWASD')))
            self.assertEqual(self.get(self.opt+2, 'H'), 0)
            self.assertEqual(self.saved, struct.pack('<I6B6B', 0x434d5405, 20, 21, 26, 4, 22, 7, 0, 0, 71, 1, 0, 0))
            self.cpu.mem_write(self.opt, bytes(80))
            self.assertEqual(self.key(26), 0)
            self.key(26, up=True)
            self.assertEqual(self.get(self.opt+1, 'B'), 5)
        called = []
        self.stub(0x26feb0, lambda: called.append(self.r('RCX')))
        for page, row in ((3, 6), (0x434d, 0), (0x434d, 7)):
            self.put(self.menu+0x2cc, 'II', page, row)
            self.run_hook(0x25e23d, self.menu, 1)
        self.assertEqual(called, [self.menu]*3)

    def test_capture_swap_cancel_repeat_and_vanilla_page(self):
        self.setup_keyboard()
        self.mock_preferences()
        self.capture(1, 20)
        self.assertEqual(self.labels, {0: 'R', 1: 'Q'})
        saved = self.saved
        self.capture(1, 41)
        self.capture(1, 59)
        self.capture(1, 8, repeat=1)
        self.assertEqual(self.saved, saved)
        self.assertEqual(self.labels[1], 'Q')
        self.put(self.menu+0x2cc, 'I', 3)
        self.assertEqual(self.run_hook(0x26e6e9, self.menu), 0x7c0400)

    def test_invalid_and_truncated_keys_fall_back_to_defaults(self):
        self.setup_keyboard()
        self.mock_preferences()
        for data in (b'', bytes(6), bytes([4]*6), bytes([20, 21, 26, 4, 22, 255])):
            self.saved = struct.pack('<I', 0x434d5404)+data
            self.cpu.mem_write(self.opt, bytes(80))
            self.key(26)
            self.assertEqual(self.get(self.opt+3, 'B'), 1)
            self.assertEqual(self.get(self.opt+1, 'B'), 4)

    def test_keyboard_menu_creation_and_mouse_alignment(self):
        self.setup_keyboard()
        self.mock_preferences()
        items = []

        def add():
            title = self.read_string(self.r('R9'))
            value = self.read_string(self.get(self.r('RSP')+40))
            items.append((self.r('EDX'), self.r('R8D'), title, value))
            return 0x7d0000+len(items)*0x400

        self.stub(0x25d460, add)
        self.stub(0x267620, lambda: 360)
        self.stub(0x266d50, lambda: 40)
        self.put(self.menu+0x50, 'Q', 0x7e0000)
        self.put(0x7e0034, 'I', 460)
        self.put(0x7f0000, '16sQQ', '< назад'.encode(), 12, 15)
        self.put(0x7f0020, '16sQQ', b'', 0, 15)
        self.run_hook(0x26bd15, self.menu, 3, 2, 0x7f0000, 0x7f0020, 0)
        self.assertEqual(items[0][:3], (3, 0x434d, 'CMTS-enhanced >'))
        self.assertEqual([i[3] for i in items[1:7]], list('QRWASD'))
        self.assertIn('Пипетка', items[1][2])
        self.assertEqual(items[7][:3], (0x434d, 0x434e, 'Сбросить по умолчанию'))
        self.assertEqual(items[-2][:2], (0x434d, 3))
        self.assertEqual(items[-1][:2], (3, 2))
        self.assertEqual(self.run_hook(0x25f027, self.menu), self.run_hook(0x25e096, self.menu))
        self.assertLessEqual(self.run_hook(0x25f027, self.menu)+8*40, 460)

    def test_options_render_toggle_save_and_load(self):
        self.check_settings(hd=False)

    def test_previous_hd_options(self):
        from cmts.payloads.legacy import legacy0117
        from unittest.mock import patch
        with patch.dict(vars(controls_sd), {k: getattr(legacy0117, k) for k in ("CODE", "CALLS", "BIAS")}):
            self.setUp()
            self.check_settings(hd=True)

    def check_settings(self, hd):
        settings = self.w+0x45f8
        self.put(settings+0xd8, 'I', 1)
        self.put(settings+0x10, 'Q', 0x760000)
        self.put(self.opt, 'BB', 0, 0)
        self.mock_preferences()
        self.stub(0x29c9b0, lambda: 0)
        self.stub(0x2984c0, lambda: 123)
        self.stub(0x294bf0, lambda: 234)
        self.stub(0x6b20, lambda: 0)
        self.stub(0x3c0d0, lambda: 0)
        for fn in (0x292630, 0x2c8211, 0x2947e0):
            self.stub(fn, lambda: 1)
        checked = []

        def row():
            y = self.r('R9')
            self.put(y, 'I', self.get(y, 'I')+23)
            checked.append(self.get(self.r('RSP')+48, 'B'))
            return 1

        self.stub(0x70e0, row)
        self.put(self.ev, 'I', 80)
        self.run_hook(0xf963d, 0, settings+0x20, 20, self.ev, 250, 1, 0, 0, 0)
        self.assertEqual(checked, [1, 0, 0, 0, 0, 0])
        self.assertEqual(self.get(self.ev, 'I'), 241 if hd else 218)
        for y, mask in [(103, 1), (128, 3), (150, 7), (107, 6)]:
            self.put(self.ev, 'ii', 21, y)
            self.run_hook(0x25434, self.w, self.ev, 1)
            self.assertEqual(int.from_bytes(self.saved[:4], 'little'), 0x434d5400 | mask)
        # Toggle each option on the existing screen without reloading settings.
        native = []
        self.stub(0xc44b0, lambda: native.append(self.r('EDX')))
        for y, scan, symbol in [(128, 21, 'r'), (150, 22, 's')]:
            for enabled in (False, True):
                self.put(self.ev, 'ii', 21, y)
                self.run_hook(0x25434, self.w, self.ev, 1)
                self.put(self.ev+16, 'I', scan)
                self.r('RBP', self.ev)
                native.clear()
                self.run_hook(0x28e31f, self.w, ord(symbol))
                self.assertEqual(native, [] if enabled else [ord(symbol)])
        self.put(self.opt, 'BB', 0, 0)
        self.key(20)
        self.assertEqual(self.get(self.opt+1, 'B'), 6)
        self.assertEqual(self.get(self.opt+2, 'B'), 0)

        # The graphics submenu takes the same space as the six added rows.
        def click(x, y):
            self.put(self.ev, 'ii', x, y)
            self.run_hook(0x25434, self.w, self.ev, 1)

        click(25, 176)
        click(25, 198)
        self.assertEqual(self.saved[10:12], bytes([1, 1]))
        if not hd:
            # No hidden HD row or active hitbox below the animation options.
            passthrough = []
            self.stub(0x3c0d0, lambda: passthrough.append(True) or 0)
            click(25, 220)
            self.assertEqual(passthrough, [True])
            return
        click(25, 220)
        self.put(self.ev, 'I', 80)
        self.run_hook(0xf963d, 0, settings+0x20, 20, self.ev, 250, 1, 0, 0, 0)
        self.assertEqual(self.get(self.ev, 'I'), 241 if hd else 218)
        for i in range(12):
            click(25 + (i % 2) * 125, 108 + 138 * (1 + i // 2) // 7)
            self.assertEqual(int.from_bytes(self.saved[14:16], 'little'), (2 << i) - 1)
        click(120, 108)
        self.assertEqual(self.saved[14:16], bytes(2))
        click(220, 108)
        self.assertEqual(self.saved[14:16], b'\xff\x0f')
        self.assertEqual(self.saved[10:12], bytes([1, 1]))
