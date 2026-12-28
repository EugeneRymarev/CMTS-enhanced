"""Native controls and group relocation for the pinned Win64 game build."""
import struct
import zlib

# Each entry replaces one direct call. Targets are local offsets in CODE.
# BEGIN GENERATED
BIAS = 0x20a0
CALLS = {
    0x28e32a: (0x28dc10, 0x23cc),  # keyDown
    0x28e40e: (0x28dc10, 0x23d4),  # keyUp
    0x69fdc: (0x24fe0, 0xca0),  # hoverFrame
    0x257f5: (0x2b300, 0x8c0),  # facility
    0xe4962: (0x291e00, 0x770),  # direction
    0x7528e: (0xe48f0, 0x7d0),  # cameraUpdate
    0xf95e8: (0x294bf0, 0x0),  # pauseLabel
    0xf963d: (0x70e0, 0x50),  # settings
    0x25434: (0x3c0d0, 0x330),  # settingsClick
    0xcaf1c: (0xaed70, 0xce0),  # staffEntry
    0x2ad14: (0x21070, 0xec0),  # selectEntry
}
UNWIND = [
    (0x50, 0x32d, 0x2304),
    (0x330, 0x469, 0x2324),
    (0x470, 0x5fe, 0x2330),
    (0x610, 0x751, 0x2344),
    (0x7d0, 0x8b9, 0x2358),
    (0x8c0, 0x9b8, 0x236c),
    (0x9c0, 0xc92, 0x237c),
    (0xca0, 0xcd8, 0x2398),
    (0xce0, 0xebe, 0x23a0),
    (0xec0, 0x122a, 0x23b4),
]
CODE = zlib.decompress(bytes.fromhex(
    "78daed5a7f7413c79d9f95b55806ec15601b030e562edb560a94ca24b9e21a7a5e22b9bbc72a50627ebc04880d"
    "5881c6b155b34a702e492556026f264a20c7b5cdb5d770ed1fe55e7aaf0e240e263848186c282d914d9aa44d7a"
    "6743136c445e0c6d732629defb7e4732c8d0d7bbbfef3cef8d6777e63bdff9fef87cbf33b3b2ac3f5162978d64"
    "738e4c2d423b11473d347f9783103556d4ff8969fa8cb33ed7e9c54949d8ab5bebef2594ff160c2aae634af8d8"
    "f0321751cc737e280b84b208c122ad91564baba49ad56b56dd2f872f8d4097e03a22f6b3f6553109ad6c9ca5af"
    "8ab51cf4b447c42dd83a2362005a95ee1543d0d2221e1691634b3680048af1b9e23aab84bbfa034061d48855c2"
    "348fe86ef5884e43131db2a18a01d9f8adc7f088aa0a2f2b54639db84532cf1a2728df5906c21a7f565cc7a5d0"
    "1191800224385d893dcb1ebb39aebc6ff05b3928d23a71bb4c970d0b76fe8132143522b6a1c876be32f3ba0f5e"
    "29ff28e3775571259470221e7181907bd990d4c64966af0c42d42ab1886803f6f8b2d65b6e0af67bbe884cec4b"
    "0468fcfe71f642a3ecce1829847cd0266868453739ed766fd40c2e8ec4e558d183656811fe6d68525fbb319f8d"
    "3d9c1e2360b4d4dcf1fcd9f877d2e3716c044f52e9899b5084320f214b434f5a38e28b5571c13f52feb9b959ea"
    "5535e1ac579958b27119d403fdb309d0ff3255c55ad9b8e22d8f0341b7475c065d9ab8c243ff16547956e44015"
    "8ff093ab32d83cce18a962155a66911c03627c720b2f802f3df4670c131ea3019c4ad1a9b446dcae1ae73d74b3"
    "a87a8d7ec5b86cd6005e4ea8c6889ce8b7d2028febb29eb886746b3d8668518c0f3c8666b1020b8bcd502d53c1"
    "ffb7e1929fc9ae6372f898e31154e859a690d9a7983d60e31c21da326a9ac6a0e04ca35370a6d12a878f23781f"
    "5cffd006699db45eda203dd405fe5bbd46d62f3929bff93606d0ce4ba629e9239c102520bbde91ac26045efe80"
    "0ca27d42e4223c843a9ea946c6d1df9131e379e8748f9194e6851127dbff46aa0cdbe1e1a95974a9153aa76267"
    "3e741662a7b53c9e5a93a62ec181db61c08103251efa80d53befc552ec9dd2c6792b5f14e1f1c93bbdf3f638b1"
    "2fe0addce346ca873d742550ee998fbd0fb459a0ff6eec5faec4f66020007865e38c9190fafabdee30bacc2ff5"
    "842d182d60bddec3a01a195cca02a0a114ba5c3d72b8a7ed147aff3eb7f92eccd68f3b1fdad045795f69163e92"
    "f11c921e51cc01a12c34961f56afc1d4e086b833de8575293fb314f3cd92400af3cd88e202cce6cfc38562458b"
    "c1ce92b97bf0f7778141e342a41264792307cd99e627b4ab25d722a7b4afb7aaa55fc6975178f92abc2cc01713"
    "5edcf0f215a17d6a093c7f099eddb2de6595c39f5fb0402e88bff17b685202f45d4be5c1dfd1548e6c9ea6f991"
    "39986c0038bf908d84f942c9877791985e7acd3497dc067f841d07616de33db9635353a3d6dcd4b00d706d75f7"
    "78ac8b166cdcdad8edb12e065b55018fb43e5113c26fd51ca6d1dfcf4947a11c534537a87628ad9ab65936baca"
    "8152f8a7b8d07e1f173e456a7cf742b4cc976335e27ce99015add7c13197fcc6ace9b22b4637e53f988dd9b807"
    "ba24f37b36901212c66c451fe58285d423ce3712fac048f82ab20ae6b45673806ab4fb83006a04b47f779ae310"
    "cf2cea19f30fe46e40b9c7784bc535b6cf66db41ef9069aac659d9d5157a239d494539a6b3444a38c538038632"
    "7e5ddee733de1d2c1e454f7e665c548dcbb4daee8955fd19a2a4f8f1399da8851acb8fce2264f9266bd8c79d94"
    "cc7ea9dd929a57feb13e525425ec3dc17d9ce23b512ae975ce5bfe2928747baa506ab7a56c52bb359523b543af"
    "09bd533cc6f0a749879e031208ed3ac2367a42cb0b75b4da61b25646f9a3b3c6b62afb074e064516cea0396c5b"
    "5153f3849ece27c1af0baf5797fc5b5c0085eea23cbd3e6745a7005920e1ac4604f645e2c1226fc4d4f2aa6c2f"
    "6364a4723db683b874793c9b71d74df9dd5b7e6a68ff2826dbf43be5ef9c8516e0f5413451022205f264181901"
    "06ee34128981b989ab65c2e1fe1cbd97189325232ee9fd5ca2ffb6c44899878b1b4bad79270122106b03252869"
    "5c09c7c95cdc88fb85b2aaebf1a55f720b2ed81e297fb8046177cf0c584f36fe0b6237d4b196196849f72e5c16"
    "82b8c54d5fda3b1d735e0f3694df89735cdd72b87b582e20e63b4699e0c4bd563fee1e834ee8289bac2528bf16"
    "053186d3b230abc5c2235ec4e969c084cf382338af28c6bb92990498425009ce777cc6e5485c883e01db508691"
    "b0377e8b20d1f7255055b201e516a0ecc9455494bf3ff420dbbdd2f924a32da4e4de990c5a775e304d2fd8b214"
    "fc3f132d84a9881cb4a4fd8fd24336528db7c012b069858eb234a7f565ac123c45f9d69918b72733b6ed2a057d"
    "24d8b310e07076017d4013500066c3b608478f485cfb47a17d1732dacf699365bde350011a780e50ecb7683212"
    "66fa501f2f174fdd2dd31ddfe7101e718cfd2fc8f4997d1cee19a764c19b606c8f0dc2764eb2d7e9664b90a13b"
    "cc1b781a77ded22f2df233afc3dea32d948d7764fd0927d19cb2f116e50f1433dc4df90871d793566edfce29e0"
    "a52be81990a278ccc98bc6ed7a32dde5b01296a3fe43a57ea74ab7d824d8addd9839bf78f379e65f207bc56177"
    "f6d1069e782afe24445e4135a21f6bff2a859e9a4582ffeca541070c04df56f423a28c2ed5be44f919c563c912"
    "8dbea7188cfe7c2b984c8103d6220e433099b294c715ea732a74955baee815222a1802ac93bafdc6fa4a454211"
    "bcef81b0aae0ed92f5840d2835974c67c9d1f7b54f54ba6cad5ab9ac36f8213c397d1503c133436b808b7f6cbe"
    "6a740d554307500b914b10b86aecf12aca078b32db019e236a0766b11cdc47f9f5d9fdf117e7c0cb65bfe03c69"
    "f6c1df61bfb026ee17160c0b3b7f0c9c28ff956ceae11f306aa45cd02dec08318afc6c8a239d0b48879bc3c30a"
    "dbfbd68fe2691812f285c22c5bd90fe314c4079888f2a70bb33824a7cf265704fbf2005b88eefa19f8d18c1bac"
    "958c9d4e3c6bf32f326e6367ba520cdfe7477291cb95f4a996f28f6533adfa643201cdeef9762186f85550f40c"
    "9a6265368de3341e0e96bb71a0a2906d514ab807e1868737e32a80ee2f824d36fbc7e36935801a92d89f66b024"
    "76df79b4c0e5b4a8fdcb2d04a5cb7f0f075d67ba77b2f000968e0d5de3e2a3269323e4cc79e3a733582890f318"
    "0ac7d3660c7c3c19310660275c1aec2534ff692434cee129207c6cd1827b885c61d70ac612c93a161e2a0dd87c"
    "d14fb52129f4269ee449f03f7df44dbcc62874672b36153dda2fe5d88f5a874d33557253bc287a8f0d095e56e8"
    "4c8cda4ff4af11ed22e5ad33d029fd9930fde91cc276f8a45a31ace565f8a6203277eeff0360953ed7064dca2a"
    "eb7180fb4921f2002298da91614aadb8a27d143a9c16ed7772ec1b3659ff8ec38e173ed8364b42e74729ffdde9"
    "59aba12558c2f90c160c7d0e2679cc06c797d9cc054574c6b84b44f6fd418e3db78fa1f81b8cddc08d6b04b809"
    "19c5f8f5d31993b97f8549b8db612213cbcd4c50a66ccb431a87f3cbf8fc2733fff64c43ff7ec13180fe1dd3ca"
    "6e21e93c2744ac1694a2b515cf52fa21bcbe3173e409edd342e746439f25011c07a7b103be369d5d20141056a5"
    "a1efb35416d7e6c3b6ee67e7a56aa1bd70b237d2a7d9ab1715e605272b66c25771323898ca834688fe90c32bd6"
    "620b9cfef720ac682b4357ecbbf2306ec735a21352be1009b24baf7d5ac60b499017d1a656704264179e1a8afe"
    "68cf1a6b9b9f1e8b2e6197e6ad36cabf6dbf192ff49b76bc46392107566512bc8869b84c86ec5f71429b193a9a"
    "c6448114ea644f42a49125043c3fc18d59091f6fbbc0a5af7e6f0fe1dd48a52d3685fe3c8dede7118372c5af84"
    "c86b6c48139d8ade5d959a3d0edfb27ec2c688700599ae2798862fea9544fb50c10b7ae9cd725f4f656ac58836"
    "35b38c6a0ca65e833f0870457fea3a7a61d77f5fc862607f652a492bcd58c874ae5cb9c1a6cdac0a7d385a15ba"
    "8608447a80de086c1b0e767493c76f76e12efc22c1a69d93294d278353da055af46de1561704df522b5a6cdaa9"
    "0c90fdbb01cab937e281b6b223df57855ba00cb1d50b22ec96e9cf991d2b995585c8d31040726c9de8566360d0"
    "d434b0dfc8f5c13adc8fe853233e38bb7e24e97f47b47ecaffb6e016cf67bcaeb208962b46821d943f5880661c"
    "905d0938d3a2f4781377ab70db5ea41a4f8ab0c7edc966e4388f49e0372a3b1c0c3d06bafd72a2fc1f2c64a24c"
    "9489325126ca4499281365a24c9489f2ffa644e173f03399ba3febf97f5bbf9769fffda6fe0350913ffe3e56bf"
    "5df3d53706d97a5332eb0aff835c63e3bf7af9eee97f613834d63ebe919066a8f7fa6aeec78ee44bc9d77a43c9"
    "d79207a00df7ee481e72240ff486e125ea80e6cdde1dbda15e3df96ab23379287938f966f2409ad1371d8ee40b"
    "c9d77b9f0782671d30f606ce3c0ca4479387b02fb3e04aa07b09a7b1653a7bf5ccd85f5997cd5b23ddef81a97b"
    "61fc50f260b22dbdcc617808c1a38eebafd8bae9114753b36363b085909ae6bac66dfefa66475d4383a3fed140"
    "43534b7dfdb6313e2bea1a1d8fd605f06b54d363f58c669b56e7f733f9563669755a7d465eb4cb97eb1bb7d435"
    "6eaadf3cce84c50b097edc601ec17a07bc2f87fa0f0bd35ec35f35176c6e682049f8392400350e3ff3ec2bc599"
    "84d4cec48f66d007ff0fb0025a377cd0eb87b13d30f94750f7437d05ea11a8c7a1fe02eaafa10e40bd08756421"
    "8ac0110bc92156c293492497d8481e994c36d53d5adf5cb72ab01975d8bcb5b97e93b6b5a991f8eb366d6dd8aa"
    "b5902da070737533509147ea5b3c4d8f3762bb2a400275c16df56addc6fa06b2adbe01a67941871678d6b4ad8d"
    "0f6fbbfe706f03d8993073a52908774701b9634b3e99b3bd80cce0cac854f79415930379b5b6f8a4a4b5df32cc"
    "4dca2193965a025c2dd016e49202ce4f72dd93027c2d8e42dfd45c3275a9cd9dbb22abcf6e23f62d163265e50d"
    "4a2e8f27794b79b73590536b81ff31e08aa79062a0b16fbc794518e32d845fc8d572f9b9247f699edb16c8ad9d"
    "141fe39d47ec3b6e9da3188343f3cfe117f291a1c879d3fc6f0e2e9615"
))
# END GENERATED


def _u32(buf, at):
    return struct.unpack_from("<I", buf, at)[0]


def _redirect(buf, rva):
    for site, (old, offset) in CALLS.items():
        target = rva + offset if rva else old
        struct.pack_into("<Bi", buf, site - 0xc00, 0xe8, target - site - 5)


def add(data, checksum):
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
    code = bytearray(CODE)
    struct.pack_into("<I", code, BIAS, rva - 0x1000)
    code.extend(buf[0x190:0x194] + buf[0x1d8:0x1e0])
    table = len(code)
    code.extend(buf[offset:offset + size])
    for row in UNWIND:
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
    _redirect(buf, rva)
    buf.extend(code.ljust(raw, b"\0"))
    return bytes(buf)


def strip(data):
    count = struct.unpack_from("<H", data, 0x13e)[0] - 1
    header = 0x240 + count * 40
    rva, raw, start = struct.unpack_from("<III", data, header + 12)
    saved = start + len(CODE)
    buf = bytearray(data[:start])
    buf[header:header + 40] = bytes(40)
    struct.pack_into("<H", buf, 0x13e, count)
    struct.pack_into("<I", buf, 0x154, _u32(buf, 0x154) - raw)
    struct.pack_into("<I", buf, 0x188, rva)
    buf[0x190:0x194] = data[saved:saved + 4]
    buf[0x1d8:0x1e0] = data[saved + 4:saved + 12]
    struct.pack_into("<I", buf, 0x298, 0x47484)
    _redirect(buf, 0)
    return bytes(buf)


RESULTS = {
    "v013": ("74462ef02e64903646c6e2f02b87e1c6b11087793474f7afcd07205d3ec24767", 0x442762),
    "garage-power": ("7f14f1fd1b167424dd6a5aea048d4dcc572fe98741a7886f0cb2d421a2db18ff", 0x4446c7),
    "v4-power": ("d509a225aec61116b786d261976898c5b6dbf3e050364298459a0074151693d9", 0x4430fa),
    "all-v5-power": ("374d9640a962fc6f5808f52a65d7ff35b1ed2f78d5e6d572469950b190fd50e0", 0x43a4fc),
    "garage-v5-power": ("c2b869aed6b34b132627e5db1765cb95020b6c28e0a4550f0dab40276f7a7f76", 0x43c461),
    "power": ("7818a16b6b378851102f5ecee9a2a7f8cee695ff65817439859a0ff5e667ec5d", 0x4398d9),
    "text-power": ("2830dfbb5df9837ae152a2022f1baa219c7a64e0e6784fd675b388328e3db4f2", 0x437974),
    "original": ("cef9c34a7cce16176173f5d7934203a33c82027b92c7c6f7182e6eb8dd207775", 0x43c05f),
    "text": ("38b2cfb22c555cad5ddd6984684149ec94d6c06426f7dd0b48aaa222713b60e2", 0x438bb0),
    "v4": ("dd88b0afab185ca6a33cb5dd1b6bd95153321c58af9bd83d455f721713a737e6", 0x4377df),
    "garage-v5": ("1300cdaed5a32024fb3ca442e22e03ae6f3822b36df7cd1d354bbd5fdf9aed4d", 0x440c65),
    "all-v5": ("89c48c7836a7b134708018398cf91129fad5048d83d9e18af90158e7214f55a4", 0x43ed00),
    "garage": ("a77cfe0b4cb969d083012cdd3ab2c9b35f2887f047088c88f96ef8fc9ccfd765", 0x43912c),
    "ui": ("f0ed95269dd6684b9d1e5fb5fb6adb708c3d0bb02d5f5553035e343f006235fb", 0x4371c7),
    "all-v5-power-cases-v014": ("182d59f7d6efff8ed5fa55933b6bac7ed8d9f3d33bac50e56d27e498f41e9330", 0x4571c0),
    "all-v5-cases-v014": ("1e7c5a2e991ee1d3f1113ee1daa07838e00a0aa58627cf614c7da1ecf54df834", 0x44e08d),
    "garage-power-cases-v014": ("d1fade713590e39c872fb5e02697332d988d566cabfe7fa49b305509799cc9e0", 0x44b761),
    "garage-v5-power-cases-v014": ("14ef528d932bae911349a12462e95146a540787c1e2e545a001df0969e571891", 0x44b08b),
    "garage-v5-cases-v014": ("945edb642f60ff5301190e7adfe23a90d1ee289de7a2327eef3d8fb7111ea1e9", 0x451f57),
    "garage-cases-v014": ("39bdca8f786f876532599adf11aeb21b5358fbbec772df3c9a945a45b1656268", 0x452aed),
    "original-cases-v014": ("86e3e5532631f60aac0fc0ecb7c1a3dd3c36b9af6127a9e35fbba0b1b67bfcde", 0x44f7b3),
    "power-cases-v014": ("4cb29331d2566a51f01fe06372e7a34a09c625baea33d66605a519dd2b779c37", 0x44eeb3),
    "text-power-cases-v014": ("60378c9b8d19c8a84ef12b0a89edb0f7eb1ed4aae5f86067f94c74f5feb0679b", 0x44afe9),
    "text-cases-v014": ("ec08100ce85eeef352659a843f0c9442771410f0300575b3d257dabaefeacfed", 0x449f25),
    "ui-cases-v014": ("d8fe2e19634169c5624a426ee2f07d9e6187ace58ad793afa608be79a41ea35d", 0x44ec23),
    "v013-cases-v014": ("9465f5d8fdb46df52eb1363b71d7b756f69274b64972c9f42dd778957d9177f7", 0x447897),
    "v4-power-cases-v014": ("80bf55cd60eed75f72c50dd997bb62fd395db519c7efa23790e703237ffb7ef5", 0x44880e),
    "v4-cases-v014": ("7fdca0eab4c1acec02825f2eff4fc0897f956a803c188bb6b0e5949a7486d249", 0x44f49a),
    "all-v5-power-cases-v015": ("5f3566281a26a1714a4446f607d828837dce3ee72c58680c38c79ad08238a827", 0x44e543),
    "all-v5-cases-v015": ("4d7c4f0bea9db37509f240bdec5061297004b4fa0e5533aa1828fc6269d572a7", 0x45540f),
    "garage-power-cases-v015": ("9d06e6247b738600a216a096abd0dea4ac46d2ed70467298a62fc600b6b1de04", 0x452ae3),
    "garage-v5-power-cases-v015": ("1f0ee397bc5749573b089e4ced7760506dce135439be1a78edb54b26e74a3d92", 0x45240d),
    "garage-v5-cases-v015": ("29626e6255fcdc705b0bc1dc8d8ece828ab868f17a7167c114d95234a278371d", 0x4492da),
    "garage-cases-v015": ("c64ceda4aaec774373f8961a6b4dfe261b375e2f82c96ef5034a3448217fbc04", 0x449e70),
    "original-cases-v015": ("37f97c6a110d81208afaeb260133d4146f9c359edee781895821fe7f798c0d6f", 0x44a9f7),
    "power-cases-v015": ("7578af8703a936a4050c44314261205a175a0bfb7d19ab8bcefb9d8eab3fbb16", 0x456136),
    "text-power-cases-v015": ("b94bbd7df6f8877810e76009fd0d59a6a29f0e3723257deebef1a186a7c8f9fc", 0x45226c),
    "text-cases-v015": ("d911f14c8927830f8c9671bb48a28c5aa98fe32ac557123ad8af4e880962f5c9", 0x4511a8),
    "ui-cases-v015": ("e7ede34e01ff2d83015a9c12ec692cdd0d682453d85329b3e8f86c61eb0b5c57", 0x455fa5),
    "v013-cases-v015": ("16e2ed10b7a450f7fbb9d0031ce3b5ba5f39f0cdb327a68ea5e04fb91610590a", 0x44ec19),
    "v4-power-cases-v015": ("1816622985a8bc7a0d08b6f7c87d311cf39ecd71af2329ac3233d8ac20d7532c", 0x44fb90),
    "v4-cases-v015": ("8cd74afc85131128fe53d846c103f0476f14c2f70172b9575a1e687ff9723e6f", 0x45681c),
    "all-v5-power-cases-v016": ("8eab878585ef1a20d12b3125ff7739f05cf4e3261bfb1fdbdfceab3867f42f2e", 0x44e67b),
    "all-v5-cases-v016": ("ce81effa9be01c7b375564bdb55c9f1ea4271d67b41b60df2c6a2e98d97afd92", 0x455547),
    "garage-power-cases-v016": ("c001d7b53417b0a0894ebba0f8d176c8b2f208a1ee0b4603ca696aef40cbcb99", 0x452c1b),
    "garage-v5-power-cases-v016": ("718c0bfba12ba43d72feeae8fffe2f40905c4b2b0fb0b85cc775cb73699aba16", 0x452545),
    "garage-v5-cases-v016": ("072f72a98f3b3137862042fc2cf99c9e8f46e48ca393f182def01fa3637f0bdf", 0x449412),
    "garage-cases-v016": ("ef2f0a06cd74df9d62927630865041a87eeab69ce3a4974213a956e6853c4ce2", 0x449fa8),
    "original-cases-v016": ("5f56c496fc7339d411610c4b0c12e20ba528ab38f705f7c238afd589bf43dfc8", 0x44990a),
    "power-cases-v016": ("8b9c1247c4d47e5b272d99a42ae8df61a007c147b25ada175413799f3e43f302", 0x45222a),
    "text-power-cases-v016": ("658309ddf884912df8c82507629e1c6d2ea1df885ecb6a687290c0a16efbb55a", 0x44e360),
    "text-cases-v016": ("e598ea46678d9311b43ab156b648a9a60084bc754b0188ccb8208bff02d008cc", 0x44e09c),
    "ui-cases-v016": ("1a1ab96f44a00303681e940dfffa3bd45a6e8ed131e7431f3525be655cce2e3f", 0x4560dd),
    "v013-cases-v016": ("5f8c05ed69eac012c298436f18c2fac95cf008dfb623ea8f2a9916edd871dd92", 0x44ed51),
    "v4-power-cases-v016": ("6aba8401f3c77b9e99f7c82cbbb3964ae47ee675589b33e6bc978c98c48d05e1", 0x44fcc8),
    "v4-cases-v016": ("882d700d57f01171b230b4f2550e28605a72f83a6ee00b42ef5f10240075a0f5", 0x456954),
    "all-v5-power-cases": ("30f5f7bba9acef1dbff6a16c76986dc2221e43f1b7cf225f0696ba52584dddcd", 0x44b10c),
    "all-v5-cases": ("4a849daaa61ddada9c463c6bacbaa50022888846e3dd48582d8a63412f59faf8", 0x451fd8),
    "garage-power-cases": ("f42c30f59dcb82dab8b4199dca43b6b62aa31bdb141fa965bb8b3aa6fd195e21", 0x44f6ac),
    "garage-v5-power-cases": ("2cb870237905c619c275a6b6d4906002f10f5f04befdd9702065be3749463c33", 0x44efd6),
    "garage-v5-cases": ("d021563e4db5d862a8a2d84b6b7368b33cb0ffd16d3ff83496af24fa3dd44cf2", 0x455ea2),
    "garage-cases": ("899c350c3f1886dd6ab2b4ae5b51b3248c5f5c77357e3b8fdcd1cb866716a4e2", 0x456a38),
    "cases": ("fc7d217ea05fa3692435f6981724d3c3e2661f5674d04f07ee67f56cdbd55d92", 0x450307),
    "power-cases": ("726f78dea99dca7bc18c8a2ff5805295cde352bcdf6fce4a8dadd6376c152bb8", 0x451c28),
    "text-power-cases": ("a4ff87dbc5b76267d8bd204ab280012980f2551bcf28228a521ebf2f0bcc3297", 0x44dd5e),
    "text-cases": ("49afbe05ae7d294385edaeb1d9f2795124174d42f0c57674be794b58c8ae110a", 0x44da9a),
    "ui-cases": ("fcfef180d5a42b786050bb067a220f4ead201c04838e3a25af982972728f53c2", 0x452b6e),
    "v017": ("6e694e9bcfcf59db286695739aae46e9ff3901b11d2246784e99775cc91ec0f6", 0x44b7e2),
    "v4-power-cases": ("7405cbe103dad009fbdcd4e08eb5f3733af72ed52229a71550585481f69c2f7b", 0x44c759),
    "v4-cases": ("22e7f837cc98cedf9ecd895993d9381a6d7614d75635d15c9fd76e47a40787d9", 0x4533e5),
}
