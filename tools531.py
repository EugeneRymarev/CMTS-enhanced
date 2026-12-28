"""Native controls and group relocation for the pinned Win64 game build."""
import struct
import zlib

import legacy018

# Each entry replaces one direct call. Targets are local offsets in CODE.
# BEGIN GENERATED
BIAS = 0x20a0
CALLS = {
    0x28e31f: (0xc44b0, 0x2404),  # worldKeyDown
    0x28e32a: (0x28dc10, 0x240c),  # keyDown
    0x28e40e: (0x28dc10, 0x2414),  # keyUp
    0x69fdc: (0x24fe0, 0xd50),  # hoverFrame
    0x257f5: (0x2b300, 0x970),  # facility
    0xe4962: (0x291e00, 0x820),  # direction
    0x7528e: (0xe48f0, 0x880),  # cameraUpdate
    0xf95e8: (0x294bf0, 0x0),  # pauseLabel
    0xf963d: (0x70e0, 0x50),  # settings
    0x25434: (0x3c0d0, 0x330),  # settingsClick
    0xcaf1c: (0xaed70, 0xd90),  # staffEntry
    0x2ad14: (0x21070, 0xf70),  # selectEntry
}
UNWIND = [
    (0x50, 0x32d, 0x232c),
    (0x330, 0x469, 0x234c),
    (0x470, 0x5fe, 0x2358),
    (0x600, 0x6a3, 0x236c),
    (0x6c0, 0x801, 0x237c),
    (0x880, 0x969, 0x2390),
    (0x970, 0xa68, 0x23a4),
    (0xa70, 0xd42, 0x23b4),
    (0xd50, 0xd88, 0x23d0),
    (0xd90, 0xf6e, 0x23d8),
    (0xf70, 0x12da, 0x23ec),
]
CODE = zlib.decompress(bytes.fromhex(
    "78daed5a7d7413d7957f236bb00cb647180c061b2c36d3540e949543d8e238743d4472670ee3e212033904888d"
    "b10a8d636bcd287c9c249518193c7d518094dd36bbdd26dbfd63d993eea99b0fc7263848186c585a22434ad224"
    "edda242436220743b3a9498267ef7d9240367bbafd7ffdce797e33efdd77df7df7feee7df78d2cebbb0becb211"
    "6bc990a945e820e2989be6ec7310a286f307ae9a669571beaae4cc03314938a45b1b1e2494ff3e0c2a25c795e0"
    "f191952544312f7aa12c168a43048bb44e5a2bad916ad6ae5bf3901cbc320a5d42c9517180b5af8a316865e33c"
    "7d55ace5a0a723246ec5d619127dd0aaf490188096e6f3b0881c5ebe0924508c2f9592f34ab067c00714468d58"
    "214c778bae36b7e83434d1211baae8938df7dc865b545578a9568d0de256c93c6f9ca47c7731086b7ca5949c90"
    "024745021b20fe3c25fc0c7bece5b8d27343dfcf409136883b65ba7244b0f3eb8b51d490d88e22dbf9f2e4eb8b"
    "f04af9c719bf1b4a4954094623a11210f2101b92da39c9ec9741885a251c126dc01e5f1ef6949a827de9ddc8c4"
    "be5c80c6eb1da72f54ca81a49202c80775828a567493d316785a4dff03a1881cce7fac1835c27f044dfcfedbf3"
    "d9d88ec4981d94169f3f9e3f1bdf9f188f6123b8634a5fc4842214bb09591178d2c291aa7005e7ff8cf2cfce4f"
    "db5e4533ce7a9589251bd7607bb0ff7402b4bf4c55b15636ae7b4a2340d0eb165742972656bbe9dfc0569e1139"
    "d88a5bf8d71b32e83cc218a962056a66991c06627c7209cf812dddf4170c136ea3118c4ad1a8b446dca91a1fba"
    "e91651f518038a71cdac01bc9c548d51393a60a5b9ee926b7af426d23dec36448b627ce036348b1558586c866a"
    "c906fbcfc325bf904b8ecbc1e38ec77043cfb00d99e714b30f749c21b4ee1a334d63487026d029381368958327"
    "10bc8f6c7c7493b441da286d921eed01fbad5d27eb579c94df328f01b4fb8a694afa2827b412905def8a551202"
    "2f7f4406ade784d065780874fdb01219b7fe9ea494e7a6796e23262d0c224e76fe95541eb4c3c35373e80a2b74"
    "6663670e74cec44e6b6924be2e415d80030b60c08103056ebadeea59f87c11f64e6be73ce5cf8bf0f8e43d9e85"
    "079dd8e7f3941f7421e5f7dc7435501e5c84bdebdb2dd07f1ff6af52c207d11100bcb271d6884ae7063cae209a"
    "cc2bf5052de82da0bdfe23b03532b482394063117495f4c9c1bef6d368fdefb8cc7760b67ec2f9e8a61eca5715"
    "a5e12316c9208911c51c148a03a9f8b0761d860617f89df10eac4bf9d945186f96fbe2186f469512c06c4e392e"
    "14ce5741cf927960e8a325a0d088102a0759dec8407526f8091d6ac1cdd069ed5b6d6ad137f0650c5ebe092f8b"
    "f1c5841717bcfcb5d0915d00cf5f876797acf758e5e0979f58201644def8089ab8007d37e359f0772c9e219b67"
    "684ea810830d00e73f65236a3e5770690909eb45374d73f93cf823ec7905d636de95bbea9b9bb496e6c6ed806b"
    "ababcf6d5db678f3b6a65eb7f501d05505f048eca7d504f76b28643b5a5f98f04239ac8a2ed85a67626bda16d9"
    "e829054ae1ef2342c777b8e0695253f52078cb22395c232e923aada8bd2e8e99e477664d8f5d317a29ffc15c8c"
    "c67dd025993fb681941030e62afa18e79f49dde22223aa0f8e066f202b7f465b2507a846bd3f02a046407b0fb0"
    "380d88063b4854b6ebd1aff41bb385e722526716a924d2f921c9119102a39cbfc6380556f9bbb9a8f2221be5eb"
    "e73207383a6c9a8087c031165bb5e9a117103edadd6877f49d1e39bc3f196b8ddf42b4fd0ab4675c4e50f9dfa3"
    "7cd15c343def0736a027251869776763b449cd57cc81f1e70bd3c030cf10e04ee129b107b7f1968a3a3935871d"
    "5f0b80a76a9c974b7a026f2422bf288775260ce114e32c181645aa32de19f2de44e47d615c568d6bb4d2ee0e57"
    "7c055e3d6b4761376a5d0de7fcb6809055f5d66015774a3207a40e4b7c61e9a7fa687e8570e824f7699cef46a9"
    "a4d7394fe9e7608005f19952872d6e933aacf10ca9037a4de89de636463e8f39f40c9040e8d05103ad27b5ac40"
    "d7901d266bc59417e6a48e56fb074e9252015a0a8ed9565373079ece21fe6f09af5716fc7b44800d2da1fcfb05"
    "a939d5dd0244ada8b3123de65c28e2cff7844c2dabc2f6127a723cd36d7b05972e8da433ee99701e794a4f0f1f"
    "1ec3c321f14ef9dd05cc42e73f411545c1b321ae07911160f61e231a1d9c1fbd512c1c19c8d0fb893155322292"
    "3ec04507e645478bdd5cc45861cd3a059086d850ca24451b93f998380c08c515b7e2817ec52594c0714ef9a905"
    "08aca5f5b09e6cfc09b1d5d5c914b4bc771f2e0b4167978bbe70280f63741f3694bf301ba352af1cec1d917389"
    "79c128169c981be8275c29a8078eb1c95a94f2876763901a49c8c2b4160e8e7ad0afce0026aa8cb382f3ba62bc"
    "239931702b080282f34295712d14115a77c3b19964241c8adc2148ebfb126c55b201e556a0eccb445494be3ffc"
    "083b6d13f12fb95b384216cc66d0dafdb1697a409745607f148c854ef28a25617f941ea2a76abc059a80433670"
    "8c8565ed5c522bfed3947f7716c6995349ddf614c17e24386311e0906bc17e6027b001988d8e65bc178a683f12"
    "3af621a3c39c3655d6bb3a7351c1854071d8a2c94898ecc3fd78b848fc3e99eef90987f08860acfa9a4c7ff822"
    "8767dc6959f04419dbe343907e90f4757ad91264f82ef3369ec6e587fa95655e6675382bb57b65e382acef7612"
    "0d82d15b94b7cc62b87be412e2ae2fb1b917f74e032b5d47cb8014b352465e36ee9496e93e8795b098fa07957a"
    "9d2add6a9320bb7061a4bf7b62fef5cf106d23904d54d1469eb8cbfe5b08fd0ab7d1faa9f62f52e0a939c4ff8f"
    "1eea77c080ff6d453f2aca6852edeb10fff253c11d957e7016287d7f1ba84c81847019872e188b5b4a230aad72"
    "2a748d4b2eeb17422a2802b4135f707b7da52caa089e77415855f0f4c87ad406945a894ce7c8adef6b5755baf2"
    "61b57c65adff123c39abca06fd6787d701176f6abe6af40c574207500ba12be0b86a784705e54fce4c1e5f98f7"
    "d40ece6167c639caff477a7fe4f94278b9e6159ca7cc73f077c42bac8b7885c523c2de9f0327caff209d7ae49f"
    "1835522eee15f60418c5c6748aa3dd8b49978bc3e48a9dd51bc7307b8780fccd9969bab21fc129880f5011e50b"
    "d339c4f2e692eb827d958f2d44f7fd02ec68460cd64ac65e27de0df8e119c82d958316a1fbee1fcd442ed71359"
    "38e57b67a431adb83a95c0ce96f6cf4017bf011b3d8baaf8793a8de30c2633ab5c3860cc6047aa12ec43b861b2"
    "69dc00d0fdaf609313c7d36d7bae05504310f3cc6041ec67175103d712a20eacb210942ec7898325677bf732f7"
    "00968e4d3de3fca3261923e4647ef4a73ce60ad517d1154e24d4e8fb742a620cc04eb804d80b68ce5924342e62"
    "d6123cbe6cf1522297d9b5dc5420d9c0dc43a53e5b55ebe7dab01478136f1ec4ff5f55f44dbc7629746f1b3665"
    "7ddaafe5f0cfda464c335e30c15f14bdcf86042f2974367aed55fd7ea25da67c4d1e1a6520e9a6ff5648584612"
    "53cb46b4ac24df3878e6dec37f04acd267dba1895b653d02703f2584d62382a91d19c6d5b2ebdac7812309d17e"
    "2f87bf6d93f51f38ec78418563b320f0e118e53f9e9eb61a6a82059c2f60c1c097a092276c906eedce63e9563c"
    "6fdca527fdbe23879f7d91a1f8c78cdde0ed6b0f98091985f9eee98cc9d37f8649b0d7612293d51399a4b29894"
    "e6218c7b0f4c887f7222ff9d8ef6fd9a6f00ed9bda95dd4212714e08592d28455b1be67e7a275e37993ab2848e"
    "e9818b63812f62008e194cd2e56f4f67171e05845569e0272c9445b44570ac7b59be542974cc9cea099dd3ec95"
    "cb6666f9a72a66b4aaec947f289e058dd0fa530eaf840f58e0b672106145db18bac2ff208fe0715c233a21e40b"
    "213fbba4d7da93568881bc8836b58c1342fb306bc877a78fb52f4a8cb52e6797fc6d903e8af68978a1dfb5e3b5"
    "cf0931b02219e0450cc3c53244ffb293daecc0b1042672a540377b12424d2c20bc2ba0c39e508227da3fe11257"
    "d5b787f12ea7d25d3685fe3281edfd8841b9ec3742e83536a4894e45efad88cf1d876f593f696344b8824c3712"
    "0cc397f572a25d52f08342a33041ee5ba14c2d1bd5b293cba8c650fc35f8830057f4a76ea1174efd85e90cecbf"
    "ca26894d3316329d2f976fb269b32b0297c62a02371181e50283de281c1b0e96bac9e30fbb600f7e4161d32eca"
    "942682c169ed139a1fcdbdd304feb7d4b25d36ed7412c8de0300e5ccdbfe40db58cab72ff70e28836ff5830807"
    "64fa4ba6c772a65521f43438901cde20bad43028343e1df4377a6bb00ecf23fad46815e4ae1f4bfadf126d80f2"
    "f7e4de61f9a4d555e6c172d9a8bf8bf219b9a8c641b9240a392d4a8f5f0e5c2a7c1d58a61a4f8a70c60de6a431"
    "727c8841e0772a4b0e869f80bdfd7ab2fc05854c96c9325926cb64992c9365b24c96c93259fedf94a5f099fdfe"
    "647d38edf92faddf4eb61b27f46f868afcf1f7b1869d5a5543939fad372db9aef07fc8951affcd4bf7e5c1c73f"
    "ebb8410bbe8eeb0aa4da1d9b096981fa6055cd43d8117b21f65a7f20f65aec656883fd7b629d8ed8cbfd417869"
    "7540f366ff9efe40bf1e7b35d61deb8c1d89bd197b39c1e8bb0e47ecb9d8ebfdfb81e019078cbd81338f00e9b1"
    "5827f625175c0d742fe034b64c77bf9e1cfb33ebb279eba487dc30f5108c77c65e89b5279639020f0178d471fd"
    "ea6df58f399a5b1c9bfdbb08a969a96bdaee6d6871d435363a1a1ef73536ef6a68d89ee2535dd7e478bcce875f"
    "7b9a9f686034dbb53aaf97c9b7ba59abd31a92f2a25ebed1d0b4b5aea9be61cb38a5de7d2fc18f07243b5997c0"
    "7b3dd41fdd9bb022fecab9784b632309c00f340ea83ef8b5aa1a7e9e6d870ff5f602fc28057df02f06d5d0bae0"
    "13e701182330f61230e8847a1cea19a817a0fe01ea4750af42fd12aa7509217950e72d41513862211960609e4c"
    "2199c446b2c854004e7ddde30d2d756b7c5b70375bb6b534d46bdb9a9b88b7ae7e5be3366d17d90a5b6fa96c01"
    "2af258c32e77f38e266cd7f888afcebfbd41addbdcd048b63734c2340fec66173c6bdab6a6ef6dbff5f0602368"
    "9c30c525287634b7346e5999e40562dd954beeda9a430a77e692195c31c9764dab9eeacbaab545a6c4ac039611"
    "6e4a0699b2c2e2e36a81363793e4725e92e99ae2e36b7114fa6c3cb1adb0ba32aa9334d999247b85cd95599d46"
    "63b711fb560b99b6faf64c2e8b27592b7897d597516b81ff4de0664d23b380c6be79a20430c65b087f2f57cbe5"
    "64929c15592e9b2fb3764a24c53b8bd8f7dc39473186863f1bc42fd543c33f655fac47873ffbd034ff07f84d57"
    "ac"
))
# END GENERATED


def _u32(buf, at):
    return struct.unpack_from("<I", buf, at)[0]


def _redirect(buf, rva, calls):
    for site, (old, offset) in calls.items():
        target = rva + offset if rva else old
        struct.pack_into("<Bi", buf, site - 0xc00, 0xe8, target - site - 5)


def add(data, checksum, *, legacy=False):
    """Preserve the previous exception table and append the new unwind ranges."""
    buf = bytearray(data)
    count = struct.unpack_from("<H", buf, 0x13e)[0]
    header = 0x240 + count * 40
    if header + 40 > 0x400 or any(buf[header:header + 40]):
        raise ValueError("No room for the controls section")
    rva = _u32(buf, 0x188)
    old, size = struct.unpack_from("<II", buf, 0x1d8)
    for h in range(0x240, header, 40):
        va, raw, pos = struct.unpack_from("<III", buf, h + 12)
        if va <= old and old + size <= va + raw:
            offset = pos + old - va
            break
    else:
        raise ValueError("Invalid exception directory")
    code = bytearray(legacy018.CODE if legacy else CODE)
    struct.pack_into("<I", code, legacy018.BIAS if legacy else BIAS, rva - 0x1000)
    code.extend(buf[0x190:0x194] + buf[0x1d8:0x1e0])
    table = len(code)
    code.extend(buf[offset:offset + size])
    for row in (legacy018.UNWIND if legacy else UNWIND):
        code.extend(struct.pack("<III", *(rva + k for k in row)))
    raw = (len(code) + 511) & ~511
    struct.pack_into("<8sIIIIIIHHI", buf, header, b".tools", len(code), rva, raw,
                     len(buf), 0, 0, 0, 0, 0x60000020)
    struct.pack_into("<H", buf, 0x13e, count + 1)
    struct.pack_into("<I", buf, 0x154, _u32(buf, 0x154) + raw)
    struct.pack_into("<I", buf, 0x188, rva + ((len(code) + 4095) & ~4095))
    struct.pack_into("<I", buf, 0x190, checksum)
    struct.pack_into("<II", buf, 0x1d8, rva + table, len(code) - table)
    # Extend the zero-filled tail of .data inside the existing page.
    struct.pack_into("<I", buf, 0x298, 0x48000)
    _redirect(buf, rva, legacy018.CALLS if legacy else CALLS)
    buf.extend(code.ljust(raw, b"\0"))
    return bytes(buf)


def strip(data, *, legacy=False):
    count = struct.unpack_from("<H", data, 0x13e)[0] - 1
    header = 0x240 + count * 40
    rva, raw, start = struct.unpack_from("<III", data, header + 12)
    saved = start + len(legacy018.CODE if legacy else CODE)
    buf = bytearray(data[:start])
    buf[header:header + 40] = bytes(40)
    struct.pack_into("<H", buf, 0x13e, count)
    struct.pack_into("<I", buf, 0x154, _u32(buf, 0x154) - raw)
    struct.pack_into("<I", buf, 0x188, rva)
    buf[0x190:0x194] = data[saved:saved + 4]
    buf[0x1d8:0x1e0] = data[saved + 4:saved + 12]
    struct.pack_into("<I", buf, 0x298, 0x47484)
    _redirect(buf, 0, legacy018.CALLS if legacy else CALLS)
    return bytes(buf)


RESULTS = {
    "v013": ("a300389ea34040ad274ba63b6f5d978e7a6549434114d8f1c4aa475b2f8fda58", 0x43f416),
    "garage-power": ("3fa1d116944b062d709b46c5c4a8b1a12460fe5cdf11d9fe56370da77d5c7ced", 0x44137b),
    "v4-power": ("68f361e2bf564596f5a11b6d602e7cf4953c83ce4e65dddc62b2720b090cd7c4", 0x43fdae),
    "all-v5-power": ("e3bad3d172e1e4e9300f0966904120df80faef503b6301373c5b8dcebae76234", 0x4371b0),
    "garage-v5-power": ("cade248b0e67adcd842211aff4893d262c717794fa8305167953379cc8a48571", 0x439115),
    "power": ("cfca6af794f27d6eff3b2f66a8fef8e2ec531d5f967557b2b1f2198a8e970ef9", 0x44254b),
    "text-power": ("d09fe5a328f89b5268cd7ba1bb6f80e30dbde4fd5952963a5447c310d5cefbd3", 0x4405e6),
    "original": ("4696bc95ce011babfd278e626bb9cdf167dd5a7280634139081849f83f7ed7a9", 0x440cd1),
    "text": ("0450582fb2e42820aaef73bc12c1f171999307b366f477e25a6b08a52d7d1d98", 0x441822),
    "v4": ("f7a7a9b60bd6a5f9d242ed6d4d1bb2a7608d7bc64d3b2691c12144d4747bd998", 0x444492),
    "garage-v5": ("e8d4a1614d0798cac0aed8eab17ec251a4386900f46043f119446ad9261c6cb6", 0x43d919),
    "all-v5": ("fb01eaa6303f43e24c3a519d5b413b44c0097209eb2d5ef78a7ed5cd8598ee2a", 0x43b9b4),
    "garage": ("1e649112d286c3d3242a0e06a1696bf3e6db5683b00b07819c7ae5b2cf616a17", 0x435de0),
    "ui": ("da429a08eeb7e09e018291863e0e3b837029a1e760006e873343b09accb1886c", 0x443e7a),
    "all-v5-power-cases-v014": ("8f9eeb57450e1332c5b033904c45fa95d5600c0bb7224ad08b55a74ba2dbfbeb", 0x44be79),
    "all-v5-cases-v014": ("f163b23196febcfcb8549f476710a2fbbe0786394eb5ce5f6d3837c72ce4fee7", 0x452d45),
    "garage-power-cases-v014": ("a98e61486c3dd540058b3f3d1719e6d75690ec09846b97bc4ff3d8da7afa6cef", 0x450419),
    "garage-v5-power-cases-v014": ("71fc045b667bada26e6efefeef997c10773717b1d718c1eeea40c005e3300178", 0x44fd43),
    "garage-v5-cases-v014": ("39fa90838419b164604f64f4305c9942c4cb6d0084e0737bb54ad949ef1c0e21", 0x456c0f),
    "garage-cases-v014": ("6d07d9ae16e4aba3b93520132879625b03e8134c17e526e88836d48170dbc4cf", 0x4477a6),
    "original-cases-v014": ("3b1e396cbca96f01fe6e52de7cb7f7dcfe05855c98809676077a827a2aa0a2ac", 0x44c42a),
    "power-cases-v014": ("3d26c8219ba5a432172d675a53efad1b6a2a33265e6655e8781dab56bbd530fc", 0x44fb2a),
    "text-power-cases-v014": ("3e57668db8f799fc7240d268a9d8e57d97ecf93a1610455cac774929fc2b720a", 0x44bc60),
    "text-cases-v014": ("61fbf62ced490ad11ea3d9cbf1d66ef40ab13d9d7a3b622e719efd146bfa7d9d", 0x44ab9c),
    "ui-cases-v014": ("dc90d04acdb32976d0840c045b302ea5ce543249be58cd71e3b23661a1225b51", 0x4538db),
    "v013-cases-v014": ("dcf198904909d9c3db487a29b5a3c41cb17f9f7c387b927d16cf738f6a1612ee", 0x44c54f),
    "v4-power-cases-v014": ("b26b6020f8c361831563967bfb6f58db061ccc68ee6bafdb78fa064b590694d4", 0x44d4c6),
    "v4-cases-v014": ("1396ac9b5fd580ac4ea690201cbcb09b188d7e24e8b534ed0cac154b2f6730a1", 0x454152),
    "all-v5-power-cases-v015": ("b2a753483828d6103bedfa35d97f147313c7258bd74626d25f668dd01ffd850f", 0x4531fb),
    "all-v5-cases-v015": ("bf7fad915cd6664b673a989da86cb9849021ff8fcbcaf623999c08c767f07b71", 0x44a0c8),
    "garage-power-cases-v015": ("33ef89cd654e31cd88dab11d5044c3b540ad31c2e677d9530d1a1e17c6e2c7cb", 0x45779b),
    "garage-v5-power-cases-v015": ("3da5beef7ded7f254797ead0d779066ead71c6448bf600a0f65d9f431ae7a7aa", 0x4570c5),
    "garage-v5-cases-v015": ("33aac242a687963eb262d2423e73dd4d6d8dbe2f0b41577c73d8be272fc2db46", 0x44df92),
    "garage-cases-v015": ("b6e54c2b4631a2ed4f221368e095ca527abf786cd195231f8619623bafd3430c", 0x44eb28),
    "original-cases-v015": ("971992fc596daf1b8879f97e969e0b570a09d24147312752cf8e68f4618110c3", 0x44766e),
    "power-cases-v015": ("a097599df748b67475048f9b71fbfb4977a2abc3aebdf74e5c0066f5978e95ae", 0x456dad),
    "text-power-cases-v015": ("c6b54f2e4b43b8ad4522bfb91f30f8f123e2132c5601a449d93afb84053ca536", 0x452ee3),
    "text-cases-v015": ("ca819ede8f68b731eb2827a4d3ff7b71fad8f47670326b6f64582c1203777908", 0x451e1f),
    "ui-cases-v015": ("17264b5020c169dba973355a765093a0f46483714458e1e6b8dd0065f4700d85", 0x44ac5e),
    "v013-cases-v015": ("d95df070d98433eb1b8eb62d8f201f1e6d212d825fe7f6ce23a1b48caca0d5e8", 0x4538d1),
    "v4-power-cases-v015": ("9e2fe4be5e64d0d59ad10aa6e75b36a5af87c1e5955c10ad97ed1a6670cdf806", 0x454848),
    "v4-cases-v015": ("80386603ffcea7349ead46d0d48330a58dc7a9083f356bb45c95a179768deaed", 0x44b4d5),
    "all-v5-power-cases-v016": ("b41fc4d643911f42fc003003ebc64766696888b0869fb880798531fa134eb129", 0x453333),
    "all-v5-cases-v016": ("05ff62ece2c909f44d729432a7bb543b9504e0ed22503b1ce6fe1071239f4280", 0x44a200),
    "garage-power-cases-v016": ("4a13433abf159a2b8854878520e4c0f887e54cb3837ea3f3d8342b49e1e3e807", 0x4578d3),
    "garage-v5-power-cases-v016": ("726ab0629ea6debe2bbe9fe569b45d78b32e43d825dc09e649701d2ba799a376", 0x4571fd),
    "garage-v5-cases-v016": ("b76154d0988a4c72bb12976dcf6838521b3db76f10cd58fc39f3fe89244380cb", 0x44e0ca),
    "garage-cases-v016": ("663b98d6c3ed202c050162e4b1332943dd6f3050fdbd1fe7f015c31553bd7d32", 0x44ec60),
    "original-cases-v016": ("4d9e1cb3ce52a400d8dd7c9c9ae9871bbb461558e0ed4d7ab8e355759be8ee7e", 0x456580),
    "power-cases-v016": ("f5ca33eb29b12c0288c827b6da83e7b305c44c3d4981fb0f070c4b3b09dac654", 0x452ea1),
    "text-power-cases-v016": ("48852d3e3f7febfe8f4b1166fc87776b99196aef1d40fd87bef337cd4b8c9901", 0x44efd7),
    "text-cases-v016": ("4dc0474449946e01c69d6e84acd0687871b4d516e8cd715eaa09fc096821cefa", 0x44ed13),
    "ui-cases-v016": ("27beb1f5636798e4c9ccbaef5836d5f4831f00e20afa9d434e263be286b50f87", 0x44ad96),
    "v013-cases-v016": ("5a032302975d7492ed2806a0c27cb2b57838cfe5cddc4fcd18cf5f045881509b", 0x453a09),
    "v4-power-cases-v016": ("a8f752914173c0f9fa19b2cda62d2ba42cd7e5b2a5a0916113f13cb98d9da89f", 0x454980),
    "v4-cases-v016": ("278f9534f801825f1e563bdbaaf97f7923b236ba7db0d2406fabd04c87015bd5", 0x44b60d),
    "all-v5-power-cases": ("92740401222262be58933d100109dac4c37617df4cab4336d0d68b03f4ec36ee", 0x44fdc4),
    "all-v5-cases": ("bd44496b7a8cbdc89b5f69f2ff1c4f8704e1a214f42883d1e4905f925917eab2", 0x456c90),
    "garage-power-cases": ("81d03dda844581424cb052f0db3ccdef80b60563a4a4a655422eb11c17c1e2f9", 0x454364),
    "garage-v5-power-cases": ("4508dfd158b63214d383e2e9f28070998e40c18364f4e011e8e3f4c191a4d6ce", 0x453c8e),
    "garage-v5-cases": ("d66913d58cad5907932831645966aeff5dc045b6e9bf9a76f638978201596a8d", 0x44ab5b),
    "garage-cases": ("987d7173c29c67b314ebd5a1f0a3a2d645701a6a0adc5bc3640673b7db03e8fa", 0x44b6f1),
    "cases": ("d2ad3747bb6d8490541d1cbe9098d057389126786043a3f796520d27020d21f3", 0x44cf7e),
    "power-cases": ("67fb467afb3099eaa3b9e22cacff125daaa4ac31d96609e44dcdf58923a78ea0", 0x45289f),
    "text-power-cases": ("0435298944ffeb982dfe8b7d9d267707fbcc886ff91013a2de9cef245ed55a5b", 0x44e9d5),
    "text-cases": ("3cf6d6c8068ac701bb22b23134ec6cb70c8ddc2da5aa4d828ab7a901fe676af2", 0x44e711),
    "ui-cases": ("0a37327743ab2bdeafd35ae4e1715ce2508377dcc15a8e21ac6e313893c08123", 0x447827),
    "v017": ("330671ec8e6b70459f5748aa3d8aea20d16377d88b7e5e49dd2e9dfa99e66fbb", 0x45049a),
    "v4-power-cases": ("8769c1bedcdbc2d1687c1d8956bf10962b1b53fdbf74c3aa5528b61b8689495e", 0x451411),
    "v4-cases": ("c037c5c17c5cfffde340b37e089c3c8305736e376ba1a74410c75e3b78689ed6", 0x44809e),
}
