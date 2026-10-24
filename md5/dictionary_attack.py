import string
from utils.md5 import retro_md5
import itertools
import ctypes
import sqlite3

start_green = '\033[92m'
start_red = '\033[91m'
end_color = '\033[0m'

pwe_list = [word.strip().lower() for word in open(r'../word_lists/PWE_WordList.txt', 'r').read().split('\n')]
pwe_huge_list = [word.strip().lower() for word in open(r'../word_lists/PWE_WordList_large.txt', 'r').read().split('\n')]
pwe_bad_list = [word.strip().lower() for word in open(r'../word_lists/PWE_WordList_old.txt', 'r').read().split('\n')]
scan_list = [word.strip().lower() for word in open(r'../word_lists/scan_names.txt', 'r').read().split('\n')]
world_words = [word.strip().lower() for word in open(r'../word_lists/world_tex_words.txt', 'r').read().split('\n')]
property_words = [word.strip() for word in open(r'../word_lists/property_names.txt', 'r').read().split('\n')]
digits = [str(n) for n in range(21)] + ['{:02}'.format(n) for n in range(1, 10)]
small_digits = ['0', '1', '2', '3', '01', '02', '03']
spacers = [' ', '_'] # '-'
tex_words = [ 'a', 'b', 'c', 'i', 'y', 's', 'color', 'reflected', 'reflectivity', 'new']
rare_tex_words = ['incan', 'incandes', 'incandescent', 'incandesant', 'incandescence', 'refl', 'reflect', 'reflectance', 'reflective', 'reflection']
colors = ['red', 'purple', 'green', 'orange', 'blue', 'cyan', 'amber', 'white', 'black', 'grey', 'gray', 'yellow', 'brown']
world_tex_words = [
    'chozoglyphics',
    'new',
    'bracket',
    'ceiling',
    'arch',
    'sediment',
    'skirt',
    'pillar',
    'column',
    'glow',
    'en',
    'joint',
    'side',
    'root',
    'roots',
    'anim',
    'base',
    'deco',
    'wall',
    'floor',
    'ground',
    'door',
    'decor',
    'crack',
    'cracked',
    'tile',
    'tiling',
    'tiled',
    'grate',
    'grating',
    'pipe',
    'hose',
    'vent',
    'rock',
    'stone',
    'block',
    'glass',
    'metal',
    'metel',
    'trim',
    'edge',
    'border',
    'back',
    'part',
    'piece',
    'mini',
    'grill',
    'roof',
    'generic',
    'buffer',
    'hole',
    'small',
    'big',
    'end',
    'panel',
    'pan',
    'plate',
    'circle',
    'ring',
    'triangle',
    'square',
    'box',
    'rect',
    'hex',
    'hexagon',
    'monitor',
    'hydrolic',
    'light',
    'dark',
    'lite',
    'fan',
    'truss',
    'bracing',
    'tube',
    'beam',
    'rib',
]
char_tex_words = [
    'limbs',
    'body',
    'head',
    'heart',
    'brain',
    'torso',
    'eye',
    'eyeball',
    'eyes',
    'teeth',
    'neck',
    'skin',
    'shell',
    'metal',
    'main',
    'highlight_reflected',
    'arm',
    'arms',
    'leg',
    'legs',
    'mouth',
    'wing',
    'wings',
    'chin',
    'bottom',
    'top',
    'bot',
    'xray',
    'chest',
    'leg_arm',
    'glow',
    'base',
]
tex_suffixes = [".txtr", "c.txtr", 'i.txtr', 'r.txtr', 'incan.txtr', 'reflected.txtr', 'blend.txtr', 'blendc.txtr',
                'trans.txtr', 'low.txtr', 'lr.txtr']
tex_suffixes += [f"{num}.txtr".lower() for num in range(10)]
# tex_suffixes += [f"blend{num}.txtr".lower() for num in range(6)]
# tex_suffixes += [f"blend{num}c.txtr".lower() for num in range(6)]
tex_suffixes += [f"{num}c.txtr".lower() for num in range(10)]
tex_suffixes += [f"c{num}.txtr".lower() for num in range(6)]
tex_suffixes += [f"0{num}c.txtr".lower() for num in range(10)]
tex_suffixes += [f"{num}i.txtr".lower() for num in range(10)]
room_prefixes_strict = [f'0{char}' for char in string.ascii_lowercase] + [f'{num:02}' for num in range(16)]

def dictionary_attack(in_words: list[str], goals: list[int], prefixes: list[str], suffixes: list[str], depth: int):
    """
    :param in_words: List of strings. The dictionary to use when brute-forcing.
    :param goals: List of ints. If any of these values are matched by a guess, the match will be printed out.
    :param prefixes: List of strings, each of which will be separately prepended to all guessed strings.
    :param suffixes: List of strings, each of which will be separately appended to all guessed strings.
    :param depth: Max number of words to use in a single guess.
    :return: None
    """
    printed = set()

    final_goals = set(goals)
    print(f'Matching [{", ".join([hex(g) for g in goals])}]')
    print(f'for prefixes {prefixes}')
    print(f'and suffixes {suffixes}')
    print(f'at depth {depth}')
    words = list(dict.fromkeys(in_words))
    prefs = list(dict.fromkeys(prefixes))
    sufs = list(dict.fromkeys(suffixes))

    for curr_depth in range(1, depth + 1):
        print(f"Testing sequences of length {curr_depth}")
        for seq in itertools.product(*itertools.repeat(words, curr_depth)):
            guess_words = ''.join(seq)
            for pref in prefs:
                for suf in sufs:
                    full_guess = pref + guess_words + suf
                    if (guess := retro_md5(full_guess)) in final_goals:
                        if full_guess not in printed:
                            print(f"{start_green}Match: 0x{guess:016x} = {full_guess}{end_color}")
                            printed.add(full_guess)

def dictionary_attack_cpp(
        in_words: list[str], goals: list[int],
        prefixes: list[str], suffixes: list[str],
        depth: int, verbose: bool = True
):
    if len(goals) == 0:
        print(f"{start_red}No goals to match.{end_color}")
        return

    dll = ctypes.CDLL(r"C:\Users\Wyatt\source\repos\BruteForcer\x64\Release\BruteForcer.dll")

    words = list(dict.fromkeys(in_words))  # remove duplicates while keeping sort order
    prefs = list(dict.fromkeys(prefixes))
    sufs = list(dict.fromkeys(suffixes))

    dictionary_cpp = (ctypes.c_char_p * len(words))()
    dictionary_cpp[:] = [word.encode() for word in words]
    goals_cpp = (ctypes.c_uint64 * len(goals))()
    goals_cpp[:] = goals
    prefixes_cpp = (ctypes.c_char_p * len(prefs))()
    prefixes_cpp[:] = [pref.encode() for pref in prefs]
    suffixes_cpp = (ctypes.c_char_p * len(sufs))()
    suffixes_cpp[:] = [suf.encode() for suf in sufs]
    depth_cpp = ctypes.c_uint(depth)
    verbose_cpp = ctypes.c_uint8(verbose)

    dll.dictionaryAttackMD5.argtypes = [ctypes.POINTER(ctypes.c_char_p), ctypes.c_size_t,
                                          ctypes.POINTER(ctypes.c_uint64), ctypes.c_size_t,
                                          ctypes.POINTER(ctypes.c_char_p), ctypes.c_size_t,
                                          ctypes.POINTER(ctypes.c_char_p), ctypes.c_size_t,
                                          ctypes.c_uint32,
                                          ctypes.c_uint8]
    dll.dictionaryAttackMD5.restype = None

    dll.dictionaryAttackMD5(
        dictionary_cpp, len(words),
        goals_cpp, len(goals),
        prefixes_cpp, len(prefs),
        suffixes_cpp, len(sufs),
        depth_cpp,
        verbose_cpp
    )

def fetch_unmatched_assets(asset_types: list[str], game_id: str = None, pak_name: str = None):
    asset_db_path = r'./md5_resources.db'
    connection = sqlite3.connect(asset_db_path)
    command  = f"select ap.hash from asset_paths ap "
    command += f"inner join asset_usages us on ap.hash = us.hash "
    command += f"where ap.path_matches = 0 "
    if game_id:
        command += f"and us.game like '{game_id}' "
    if pak_name:
        command += f"and us.pak = '{pak_name}.pak' COLLATE NOCASE "
    command += f"and us.type in ('{"', '".join(asset_types)}') "
    command += f"group by ap.hash "
    command += f"order by ap.path "
    resource_results = connection.execute(command).fetchall()
    return [int(row[0], 16) for row in resource_results]


def add_delimiters(words: list[str], delimiters: list[str]):
    return list(itertools.chain(*[[word, *[word + delimiter for delimiter in delimiters]] for word in words]))


if __name__ == '__main__':
    char_name = 'rundas'
    anim_name = 'run_shot13'
    dictionary = []#char_name,'new','old','cooked','bountyhunter','and','of', 'corruption_of', 'darksamus','dark_samus', 'by', 'samus', 'bounty_hunter','bounty hunter','bountyhunters', 'bounty_hunters','bounty hunters','corruption', 'corrupted', 'bounty','hunter', '00', 'gfship', 'cinematic','cine','intro','scene','cooked', 'phaaze', 'phazon','phason','s', *char_tex_words,'face', 'head', 'skin', 'flesh', char_name,'blink_wolf','blink', 'wolf','blinkwolves','anim','anims','animations', 'additive','add', '/cooked/','cooked', 'boss','loading','leviathan','bryyo','seed', 'seed_bryyo', 'bryyo_seed','landing','site','landingsite','landing_site','metroid','zip','hall', 'generic','turret','turet','turrent','landing', 'generic','hall', 'boarding', 'pirate', *string.ascii_lowercase,*string.digits, 'world', 'gunship','space', 'worlds','areas','world','area','names','name','room','rooms', 'outer', 'orbit', 'planetary','bryyo','skytown','gf_planet','sp_planet','samusship','planet', 'world','planet','!','world','main',]
    dictionary.extend(pwe_list)
    # dictionary.extend(pwe_bad_list)
    dictionary = add_delimiters(dictionary, [*'_'])
    # dictionary = [*string.ascii_lowercase, *string.digits, *'_/',]
    # dictionary_attack_cpp(dictionary, [ 0x508e395d70ad8a3c, 0xce6469fe7e203475, 0x9a5c38f61c32950a, 0x67e306e5055ad34f, 0xbd0d783d3ee6d24f, 0xfc02572963e5c9d5, 0xe5a8dfed24b2f64b, 0x0054b519f03c3f00, 0x0059d8b4b97bf2b2, 0x005d93a0be3e5d28, 0x00c235d6d7c1203c, 0x01f73c111c2cca9e, 0x02ad8944570f6f8b, 0x0389c1953b30ba92, 0x03c04b73a62014c5, 0x03ea242d08de373c, 0x0420831d15b32998, 0x046074fba2e703cc, 0x0490256407c45a96, 0x0492b8bf72b16a4d, 0x04df141634c3dd3c, 0x05a96f663bd86201, 0x05aaf450d80cccc6, 0x05ac356848045d92, 0x05e7c1b7e6e36bbb, 0x05e96c8aadaddab4, 0x05eb1e8f17debd23, 0x05f555d07aaa36a5, 0x0664a57251524c48, 0x0675fc8fe8cf9467, 0x06bd9e8de74b85b2, 0x07dad705b9f7a163, 0x0875c23c397beb69, 0x089b505b638359ca, 0x08bf9b88130b17bf, 0x0905f660fe52477a, 0x090b8852e05453ea, 0x096e46f34f2e4e21, 0x09c628c37337fd8b, 0x09da1ed5558c9c55, 0x0a6569f197796eba, 0x0af4535de2717da4, 0x0b1fde0d456f643c, 0x0b77343bcbe0bf92, 0x0bc6cb785041f6b1, 0x0c3eed40fd77c8e7, 0x0c48b07a493ec5c5, 0x0cb8353b78b3fb3f, 0x0dbd36d31be78727, 0x0ddb0329f0c7a352, 0x0de9e74aedf9024f, 0x0e0a0b88abac4ce7, 0x0e277957ca1705e4, 0x0e2eaa2338dd7f19, 0x0e3ef2a08adaa24b, 0x0e63797853f5cb38, 0x0e8132d7e447dcdc, 0x0f217d1218599bb5, 0x0fa13f41e874c519, 0x0fa2bd65f27f5107, 0x0fad5112a6bb8b71, 0x0fc797be1d1da6d6, 0x0fc8f3bd3bce7911, 0x10038a6950930cd6, 0x1055f0032de8f9e3, 0x10df40ea3f371481, 0x111f463598f9f830, 0x1143d4d4733fdbb6, 0x1153ac25599d7fab, 0x125f762bb2df082f, 0x12f72042b8ff41a2, 0x12fb9cefaab3f12a, 0x130a7cf5c50c030f, 0x13b819d646c2a533, 0x13c287aba5a48876, 0x13c3c039114a2e35, 0x13c4d09ee5213723, 0x1411ce924def205e, 0x141d77f7e34b275e, 0x144b6ca1a28b047f, 0x148709537cc21289, 0x14898e549e544d13, 0x152912b2cfff38e6, 0x152d5631b9def51e, 0x1530816130a894d3, 0x155dbcd4e9a4ef36, 0x156556945fc98fbb, 0x15ebcdb58fafa767, 0x164ef613f719e4d9, 0x16802385a7b457cb, 0x16c9f69c80086efe, 0x171158af540c15ba, 0x1795820e5e9d9263, 0x18008ddf4f0baa76, 0x183d032159aff9af, 0x18740bca6bc44315, 0x1891cb2bb1aa1545, 0x18f2912fe7ece1d0, 0x18f4eeeec535e277, 0x19282552e56f1cb9, 0x193c1149f9c81221, 0x1942d7dee10cd8ae, 0x19534a16450c6272, 0x19cf124a72f33ec3, 0x19ddc6d1e8c3fccb, 0x19de23d3a11c4390, 0x1a1237be067dbd51, 0x1a24d37b72b7ad75, 0x1a4d1eee1acca258, 0x1af1f2590b72690f, 0x1b0485ca3a01dd73, 0x1bb4b65f4afefbb6, 0x1bd27162b0b772f1, 0x1c100f90d9af72e4, 0x1cb3db594f9db1d0, 0x1cbf7ff3594c63d4, 0x1ccecf6f0056604a, 0x1d5f031cb98ad84b, 0x1dd24747a50162db, 0x1e7692287dd84c90, 0x1e83ef2645d8c7fa, 0x1ec3aa148a36f001, 0x1f39e5d516f1d90d, 0x20a4a70415908883, 0x212374d0ed9c6643, 0x216c19e3ce79aceb, 0x21ad9ab495324d0b, 0x225268697048d5f0, 0x226398b821abc783, 0x226f3e2f5fb28569, 0x227268a902b512f5, 0x2330965ff724e80e, 0x2352fbaa1104bcc6, 0x23af15b03a198e5e, 0x23cf599e7e7e6d20, 0x24d62bb8b39cce86, 0x2519a6ca139d1cf1, 0x25a1b1befa731183, 0x25cb75301caa25a5, 0x2670c049ee90891d, 0x27570cefb059fccb, 0x2794c4e251582741, 0x280293373da952c8, 0x28339ef1f895007d, 0x285ab2284142e9c4, 0x2864573f0d80c748, 0x28852d8326e59b81, 0x28c942f9e13c4cf8, 0x28e474759972e6c0, 0x292bc6762c7f48ca, 0x2959b683585ae49b, 0x29794ecdd26f66d8, 0x29c74771e986af30, 0x2a37c7cccc1274b9, 0x2a5a7db4a169bb12, 0x2a85b3a4de89d399, 0x2afea60284d6825c, 0x2b38174d366b30c2, 0x2b61ef696a363735, 0x2b9b02f5db4672b4, 0x2bebbfb3d8827d4d, 0x2c1e2b6aaaf62437, 0x2c45350752b232ed, 0x2c6e8fe49ba32136, 0x2c95b80bc865642a, 0x2cc8b1f9be3661ff, 0x2cde41059be978c2, 0x2d1743440424fde4, 0x2d4ee28815c9edab, 0x2ded6ba146100958, 0x2e3fe91ffed73d96, 0x2e44c4879ac3a712, 0x2f297927123e1852, 0x2fb938a97b69cbf8, 0x301d30e098d763d6, 0x30372ce8b1984934, 0x3073f862a7f2a0d3, 0x307eba72e0a6f9d5, 0x31006e558def9996, 0x3141684183abb830, 0x31eea54aa933d485, 0x321a1c3daff14ee8, 0x329ad6a83957f788, 0x32a21a9905cc3b41, 0x32d83ac054dd2842, 0x32fe929173b2b3db, 0x33452b80d73368bc, 0x33b41760b96cac02, 0x33debcdffaff6529, 0x3436bc4a3451e8ef, 0x34441845d999a29a, 0x34a43aa681553694, 0x35a346fcd9e4c6ac, 0x35a7831cf3b1c657, 0x35e8f5a08a8bd58e, 0x35fa28585d6e69fd, 0x3627a1c98c90d0e1, 0x364a11f10a6ace28, 0x368a347ad1efc1e2, 0x36bfca88e9069e1f, 0x36d30c2960855b5e, 0x36edce2368066200, 0x3710a30848a864ff, 0x376d32473303161e, 0x37745c85023a9cb8, 0x37bca077de93806f, 0x37de3975c8b5e70d, 0x383999b67525cc74, 0x3899173c64619373, 0x397785e988464f45, 0x3a0b5b993e23e633, 0x3a93cb8bae87b514, 0x3bc7c3edd1aa6dfa, 0x3c3bfd92aece734d, 0x3c3f44ef7f461c8b, 0x3c7c8e2003af5b94, 0x3cb9e595db3f232e, 0x3cd18103d934bc31, 0x3d15c0f820207f5b, 0x3d53acdc37fe3a4c, 0x3d77d9b26635e290, 0x3ddf6a3725809847, 0x3e118dd6b420e433, 0x3e33eff071f18f65, 0x3e37807ba752b886, 0x3ebd080b65a7a807, 0x3f027c1a2bfb4cb3, 0x3f88b40ac513f878, 0x3f9e5f14433adfde, 0x3fb9d57836e0a7b0, 0x3fca4f15b593fd36, 0x4028f127aaabd2e6, 0x402c39a360ade71f, 0x40ecd39259202723, 0x41ab55efe58db90f, 0x41ad709ffedceab7, 0x420317007c4aa535, 0x42181654028bccba, 0x4219df8f57f1c39a, 0x43205ec632625d27, 0x43e7647247ac6f09, 0x43fd1de02d816283, 0x43fd4485ff9d274b, 0x44011943ddd55429, 0x4403a6f499e2af22, 0x44121fdad4c30dfb, 0x441cf90b4a4db82d, 0x4450cd0528893393, 0x44cccfd8c99fc18f, 0x44ebe0862e27ec10, 0x45fbe1941a8244a7, 0x4684cd3c450a97d2, 0x4698da631ad5408e, 0x46a9563e52f4784a, 0x47b18e3e442471e5, 0x4898be2fc16e5437, 0x48fcd84d123ae362, 0x491fc109f9c59f2d, 0x49339cfe2b764c20, 0x49b44934fdbdb774, 0x49ecdd0c601ab710, 0x4a41a34601c1098b, 0x4aeb2fd3d11aeb14, 0x4af44ac67adb6826, 0x4bd75541968a4547, 0x4c4a0055ff0a0638, 0x4cb04f9181e697ca, 0x4ce0f32a0b7fea76, 0x4d086888dc55e545, 0x4d80fff1458b337d, 0x4d9c8e6263e770e1, 0x4dbf4412a1351f34, 0x4dc6a3a25ee00444, 0x4e9cfc4863a018a1, 0x4ee232f29dd5a512, 0x4f38cabaec6026b3, 0x4f3bd9f209f9aab2, 0x4fce2ba9900b7237, 0x5009b83e01921d18, 0x50248908d13011f7, 0x513cb9f239bae8dd, 0x5153fbace58dd3b3, 0x51e45f58d17b95a5, 0x52150bf9f6653353, 0x52636daa5b8cd6c0, 0x529dbb5617867d92, 0x52a8456b6fe73bb3, 0x52c8abbb2b19612e, 0x5311f1e8cc9c2dbc, 0x536e3188a8d497a4, 0x53e1f147e73865a1, 0x53e3f733d2091803, 0x5403a616827e151f, 0x545674db6e835e6b, 0x54757c26d9f7862f, 0x549e3f9c50bd21a9, 0x552fd8379653b89a, 0x554fc6b88c152180, 0x5576291ba2541a6c, 0x558939319620fd88, 0x559bbd1ab8509322, 0x56033aef6051eb9f, 0x56333c5ee74a5b7c, 0x56746dccce7a8384, 0x5709598fe1370c77, 0x573bece1dc7c3f2f, 0x578b6f9793a8c5b3, 0x5804ee344ebb60e4, 0x58217a1ee437e1d5, 0x584f2ae21bb3de82, 0x586488a02a08f7ec, 0x586c1f1270d3b1cb, 0x5879fba5285276a3, 0x58a9d4e8d12f90f0, 0x5a4cc622ec3ee27c, 0x5a8081f1a3b37c28, 0x5aa4ab05b0ff7f06, 0x5b8bbf4b6f005e06, 0x5b999013e9fdf2d7, 0x5bd6af19d8f6c2e1, 0x5c012c07bdd66ad0, 0x5ce4f88412598110, 0x5d54a5bf5e1abc59, 0x5db35a221e766799, 0x5e1ce7c48f2178dd, 0x5e33e31b0da697fe, 0x5e95cf2c72884ebe, 0x5eb2ca794894b9f3, 0x5ece4fdd13b91a5c, 0x5ef633d5bc22d643, 0x5eff984f8a6f31b8, 0x5f0292dcc821597a, 0x5f7e57573a1a198c, 0x5f8c041408e109fd, 0x5f9ccb03218ab68f, 0x5fa0456e0433d828, 0x5fac66a2118266e9, 0x5fb32d1fa5792b9d, 0x6019756820afc36e, 0x605ceb26c30f7297, 0x60768be027745300, 0x609f74e8b5ff9d49, 0x6114e6f9b1d1b4e8, 0x613682354ba57d56, 0x61723fe008639e50, 0x626e09339585e602, 0x6277e8b000632ce3, 0x628f254dd8afd23b, 0x62d40ca2f908fb4a, 0x62dc4b793afe2303, 0x63344da1b78a8eb9, 0x636e47f0de4cdf91, 0x63d8c2a48c4e4ca8, 0x63e4eef73df3f631, 0x63eb79ba790fdbd4, 0x641e5b071d3a68c4, 0x641ff374fe58e39c, 0x64359e2a62e05ba5, 0x6496908bed510d01, 0x64c8420546e29e93, 0x64e8f7059db1c065, 0x6524c264284485d0, 0x65b5b6e2cab59f64, 0x6639c2eb1a6e08d5, 0x668d32578a3d6818, 0x66c3a2f43b71ab1b, 0x66cd39608fde79f2, 0x674c5fca8c88bacc, 0x67567c98afd822ac, 0x67ca908fa8c0ffa6, 0x67e151ff3255eaa3, 0x684f3172ed77f0b0, 0x68516d9332b673ad, 0x68bd9fae25a21c7b, 0x68d0ad01d8063f35, 0x6932e61dfceed408, 0x69785241e46e1dc6, 0x69e0f03f1049a1bd, 0x6a01ad5dc96719cb, 0x6a1403c1ec416464, 0x6a9169ebc99bbc8c, 0x6b2a5024ac659c42, 0x6b3131e4bdffd6e1, 0x6c03f9926d6844ff, 0x6c4cce389b172a93, 0x6c8afc47602bf0e3, 0x6cb894ffcf8bdaa1, 0x6d2efe6609e7afa1, 0x6d98e53a367eb744, 0x6e4350f5c8085a2d, 0x6e70c526773ac6e9, 0x6ea087c5607392ec, 0x6ea8bc7f9f4d22a6, 0x6ef0b0f952c1008e, 0x6f2a9e6784446f3c, 0x6f7abbc43f512b2e, 0x6fc26187184ccedc, 0x7057042a79bab800, 0x71171057f81cf561, 0x71881d486d8775b2, 0x7190b6ebe62ce2e4, 0x71a63209c4e750c4, 0x71de59960401c10e, 0x726312a8c7a670f1, 0x73961acec3eecc02, 0x73d5a1d8fc7b13c7, 0x73ec213eb7596769, 0x741d3b2e607c974a, 0x742831168a95b2af, 0x745ea79b79bee01b, 0x746c20abc8b5ffa0, 0x7473ee500e81c4d5, 0x749e2ed7aa198627, 0x74a5e1139c3020ca, 0x74aabc7576ddca77, 0x74b5693f3de2bffa, 0x74b66be065ccea0f, 0x74ed697bf93cf7a0, 0x750ecf72cd28f056, 0x754494d3d502ea34, 0x754a1db62a21a286, 0x754ddcb7618fde76, 0x75c7b409086b1563, 0x75d73c4dd998a724, 0x760e7d3d1e20ad50, 0x76600a5f94e67129, 0x7687db27cdd8b8e5, 0x76fc4ed96e0eb424, 0x7717771143d7d65f, 0x77539391d72800bd, 0x77c9ea589bfca431, 0x77e3c4b786c55926, 0x7958c8618d80f72e, 0x7995f251fb79b8af, 0x79a59fa27d13724c, 0x79d9c1d7a27ad257, 0x79f82288b1eacc3a, 0x7a1874b46e6590fe, 0x7a403816a2a569ed, 0x7a474e0ebc7a47d4, 0x7a49d3244b4a0932, 0x7a58cdc56596f3e6, 0x7a8f8ad53a343a1b, 0x7aa7a9c4c7da190a, 0x7ae436caa275648a, 0x7b1f110b97e9789d, 0x7b20a5d491eec0a0, 0x7bb9f36745fc4054, 0x7c8f28d634506680, 0x7cc43c77c29deee6, 0x7cf1c7dfea43d9c0, 0x7da5b16209f0fa48, 0x7dcb7d2bec8edc79, 0x7e1d4f38efb1fb64, 0x7e5ac2233ea93a44, 0x7ec3f34f88c15c2e, 0x7f43cb362597f10f, 0x7f5da54ff1bb5362, 0x7fe12a34c5bb6102, 0x801f383ed45f6266, 0x80b23ab3c40b2540, 0x80f7e5a099af8020, 0x8166d924cab138b8, 0x81e7c0c03218214d, 0x82082a322ce4ade2, 0x82a60056f1ec0eb8, 0x832ef0c04cd9c313, 0x8332818e764a2278, 0x834375d21f76f662, 0x8391ebe8fe428820, 0x839a200ec8e32499, 0x83b55f4708841266, 0x84496ab4387efd88, 0x84803bf8159fc8b8, 0x851a7d3279ada195, 0x8535e6856636fcbe, 0x853f63416221af50, 0x854d889abe2dc056, 0x86697e61a194c23f, 0x86de6c9e8674fd28, 0x86e055b73c0094fd, 0x8771f060a9e57b52, 0x881786ba5468a1d3, 0x888f03d3b80b7610, 0x88914c3a5e6f60d8, 0x88a05f1d611d6eac, 0x8901287c08e6dfd9, 0x8986238d6c4f59c2, 0x899270a86c6a4a14, 0x89f9c64e60162d1d, 0x8a56491a769c9acd, 0x8a72b4e17298aacb, 0x8a7ab98dc0293a07, 0x8a7c8bb1a51a21d4, 0x8b293dfd40307ce1, 0x8b4b40e31e5fdc1d, 0x8b60282d9d4541fa, 0x8b7bb70b0cb0a0cb, 0x8b992c83ccbf2d9d, 0x8b9c7770414f9f6b, 0x8c473b14f87df69d, 0x8c54ee2a24c5c87a, 0x8c80eca3d8e67bfd, 0x8d42a571e968c46b, 0x8d5e2d4b130586a8, 0x8d6608344de03c6d, 0x8dba3658461ead4e, 0x8de46c98ef7e73cd, 0x8e0c75cc1adba55d, 0x8eeade6ace988032, 0x8f0de264c582ef91, 0x8f153f00cb075728, 0x8f36c301f0a87ab8, 0x8fb6948910ec80e0, 0x8fea6480b025c42e, 0x908b5e5f20b2913c, 0x90d4edcd7c8a44ba, 0x9128e08417262fcb, 0x9146c33f525a87ad, 0x914ecb3bd0b0064a, 0x92805f0df50f1671, 0x92972113698f4d6a, 0x92a3ca5ca7c475f2, 0x92c9df33fbb4b28d, 0x92da55583ad2bbd4, 0x930d859a200c9e68, 0x9331947c4a576c8e, 0x939264283457dda8, 0x93ca277a1f7c83c8, 0x93f85cc341fe3613, 0x943575ee980e1e54, 0x94463b11601fa570, 0x94719b9de6b430d8, 0x94a2d0c3204a1f11, 0x9556be7c7d6ac14d, 0x95871713ba4d913f, 0x95ee7f4f2a0f566a, 0x966da43827b7be52, 0x96e6f8dde41a300a, 0x97be5fe018aa1c01, 0x97f45b39ee8bde85, 0x980b47ffc3d75fea, 0x986025101d8d2bcc, 0x987cf3eebb516cdf, 0x989e05cb28f6bcaa, 0x99e4ccff30443aac, 0x9a08ae95b2314e90, 0x9b0f0e5e957ad973, 0x9b19a19e75b3a620, 0x9bdaf9a8aa7eb9f2, 0x9cd48242a65a8462, 0x9debb69ea90a1231, 0x9f7af30c352c5b89, 0x9fab2881953f1c1d, 0xa005288af2a05da9, 0xa0256ca88ce7ac0b, 0xa04b691b368c7d1f, 0xa06b3a97f6f662ce, 0xa14bde60ab57affd, 0xa157fcd9884eb551, 0xa166c4f9c9c595f8, 0xa198e34e5849f240, 0xa1b8b7f689240f61, 0xa1c5674537f594c9, 0xa1f785df11e41884, 0xa302fe8a4e22dae0, 0xa30b86dcf0cb2516, 0xa4f474a3078a5583, 0xa583e3deceb591e5, 0xa5932c0bfea209fd, 0xa67bcae387253a88, 0xa6e0464d590b28cc, 0xa76d77fd3f8963f0, 0xa77bdc54cb19896f, 0xa781e766c02b5a38, 0xa8010492156adad5, 0xa8141e620db3f311, 0xa82acc977029e468, 0xa83d5f0ebb94b22c, 0xa86a65d476b62686, 0xa89b5396c29bf7f8, 0xa989c05295913001, 0xa9be1d90a11add52, 0xaa13b5a8f3213629, 0xac5e895e4a7afd3b, 0xac665850bb95d0bc, 0xaca0672bcd368709, 0xacff75743f4eaa07, 0xad0e0aaa07a84bdd, 0xad34f2fe67d34d3b, 0xad495779b968c3b0, 0xad51b66e38e97962, 0xadb8964cbf9372b2, 0xaf10c12face7d5b1, 0xaf2bd1b4ca850d94, 0xb02ed268d56670c2, 0xb0bbe4da5240a8d3, 0xb10d1298075dbbc4, 0xb15e08fd7926a10c, 0xb166f9f705a1a160, 0xb16bbf30bf12349c, 0xb1c8a0c8159fc516, 0xb2a4b7c40626c730, 0xb317810044a887bf, 0xb365e0307acebab3, 0xb45a00f6ff17a203, 0xb4ac74ad44bb72c7, 0xb4e91f771151897d, 0xb5713c3ee562d1ec, 0xb5aef9c033ca1626, 0xb5c4218b606f69df, 0xb5ff3c6bcabaabf4, 0xb66a0c449ae20b9d, 0xb72742f93c2f00a0, 0xb7c990e55726fbf2, 0xb814f8d6c4b09ca3, 0xb8418cfdd48c85da, 0xb877f929beb6f522, 0xb8a1e24eec64dd30, 0xb8d96ad7dcfcd311, 0xb8edbf19c7bbbd01, 0xb9dfafa13dfed68a, 0xb9e81bcf37b2f2bb, 0xb9fed633f874d377, 0xba14c0ef837397c8, 0xba689977b2b178b2, 0xba8b539c3b6a3782, 0xbaa67b65d4435074, 0xbadd28432be7ade1, 0xbb3c332c21dd0e73, 0xbb45d172035d4640, 0xbb496ea256f18450, 0xbb652b30e0be549d, 0xbb70e326caef4825, 0xbb7a79871bb10734, 0xbbb7d72ea9c0cd81, 0xbbe462e017597613, 0xbd6b763e2fec2705, 0xbd75de0a4ae4a70a, 0xbd8160b369e349dc, 0xbda03ab836a007ec, 0xbe2f8d3961275bf4, 0xbe79a245a48c6600, 0xbead08572fe37ffd, 0xbefe06613fc49417, 0xbf3a2507cdb0ccf7, 0xc04889eda85f4dfe, 0xc14f0124f8849715, 0xc150e380f21e14a5, 0xc1562e616e5b63e2, 0xc1b982df83f6982a, 0xc26c97f43c683395, 0xc2a0b0ce6750a612, 0xc43d9169f653f5f1, 0xc4a8d2e4a363d526, 0xc4c9b3a0b1a1adf8, 0xc52f5ffc47e19b4e, 0xc593ab4aa00202aa, 0xc59ee02aedc0383a, 0xc5e707de02736211, 0xc61b75bcf2e8aa07, 0xc6608c9713c7bba8, 0xc6dd9dc659cf8535, 0xc71dc6e7391b355f, 0xc7a810e1b9f98a6a, 0xc83d436b041bb174, 0xc87d81f7977fc477, 0xc8959c238a66ee67, 0xc8b36624005e6ed3, 0xca8b9067c7408911, 0xcacd92ae7d94f43c, 0xcaf72ae44befe041, 0xcb01cddd0a268489, 0xcb058720cf74971c, 0xcb82bf765432a15e, 0xcbba81a7281b5029, 0xcc2a35b0aa928a1c, 0xcc2f9c2b54f43e30, 0xccbe63f4b417b63c, 0xccd4e2ad5b288203, 0xccea10c015115518, 0xccea6a8f0bb437ff, 0xccf64b40597b98dc, 0xccf6a30fecdfc095, 0xcd3126277771ec3a, 0xcd52ae4dd612d246, 0xcd5e5a8287222ed0, 0xcd642964dcf245fa, 0xcd93de0a82942f4f, 0xceeb0adb536160fb, 0xcf20c63a9e106d64, 0xcf424476e0e7af6f, 0xd002ba3603959313, 0xd01f2f8815db0cd2, 0xd0be334e83f0ea9e, 0xd0d29e0ea43acfad, 0xd112a7e56aa7cbf6, 0xd2071448f746854f, 0xd2b2497d701741d8, 0xd31e759ea285d10d, 0xd387f049879b7841, 0xd438834f7399318a, 0xd4b911f262f09435, 0xd525f1fcd6761a3a, 0xd5737a29132aca2c, 0xd5a2adbfa96a3e21, 0xd5ae38c1733726f4, 0xd5bd791822a5d744, 0xd62643c963078fac, 0xd6e3592d1707bb6d, 0xd70b1740bb4990b5, 0xd796bedefe322dd0, 0xd7b0172df10ae0c3, 0xd7d47dae4eee1d5b, 0xd8393755cc3070ad, 0xd83b1272e87abcc6, 0xd86e4041a4b00de9, 0xd8e4be36ef9d984b, 0xd997ac42ce5bb6a2, 0xd9985e367bcd509e, 0xd9f7473fbe9ea054, 0xda068ec0f75e85ec, 0xda42204d1dc23653, 0xdc2948176a689c47, 0xdc33ecdd229ccd5a, 0xdc6f91d83ee95664, 0xdd1e42895e873fd1, 0xddedf183264a5b21, 0xde100150fda4563c, 0xde22dccf4f5ea06e, 0xdefc4135e456b85d, 0xdf2b7253283360da, 0xdf82f3ddaabfc319, 0xdfcfb87624abd0ec, 0xe00993325c1cdc67, 0xe01cc5573d419a36, 0xe11318cdcc6d71dc, 0xe123293e17a454a9, 0xe1475a78b7866b3c, 0xe1b712d6ef542e68, 0xe1f7c67f43d838ca, 0xe1fd7f400c968368, 0xe26adc3b6f4cf934, 0xe2c86df3e2b57696, 0xe3336606e39579ba, 0xe369e9f02249cb5b, 0xe4323b0b9cf6f06b, 0xe4ecb10a59411548, 0xe4f7d6e4f14ec3eb, 0xe5cc991ca74c92af, 0xe76e322f4e340837, 0xe7b9ca321d58dc85, 0xe7c7fe7b6771b7da, 0xe822c39cbf093380, 0xe859932cd99d0129, 0xe85ba69fa579bd71, 0xe867a17557560456, 0xe91b795185d522b2, 0xe92aaaf00afedeac, 0xe995cd6a6543731b, 0xea0708abc09d3dbf, 0xea8ac59027590c62, 0xeb7adede411a11a6, 0xec0c5d983611374e, 0xec20ae74810b41c5, 0xecd2324efa7ba712, 0xed1aba6dc0450dea, 0xed4a6316d48e42cb, 0xee3bbbe4e43f88ab, 0xeec22af69fe03d51, 0xeed248ce82d28511, 0xef2a9ff4d1928414, 0xef5cc9287cdc96b5, 0xefaf01d46eb83c95, 0xf0153e205f69a598, 0xf023308807a54f4d, 0xf0521316feb0ebbd, 0xf0ac808f4e3c893b, 0xf0ebd86cb571ffe5, 0xf13c1485d7659dcd, 0xf153f6c5473069d1, 0xf1d3205805059d37, 0xf1e5d70fc9ad9784, 0xf1fda25682fc5838, 0xf2243730c03f6aa6, 0xf23fa7d34e586428, 0xf2ab5498cd5242f3, 0xf4441ebfc0c3cbf4, 0xf450e60bf9d9873e, 0xf48fd91077b81d0d, 0xf56fa87d00ecc5e9, 0xf571d5fdd1c66f79, 0xf586bec886b77aa5, 0xf5d96b36a1f4d838, 0xf5ff43c48e32689d, 0xf66b13aa2819d55c, 0xf690cf74719dcd21, 0xf6e8541431cddb5d, 0xf6e897b98bf10ac3, 0xf73132b87c55318b, 0xf786c2c4728275ee, 0xf7928a516143df0c, 0xf7ce88be2b3fae50, 0xf7d8ebd4d42d957a, 0xf81046baa73c889e, 0xf81a4af4e47c5d4b, 0xf81aed3af88c7e0b, 0xf85189fc7c1b9954, 0xf8e8919e55d949d6, 0xf94b86bb7b8c4747, 0xf954da453ac4ec07, 0xfa85d30590864182, 0xfb9b8f1190b7a362, 0xfbe9cf2b9b6ba6f4, 0xfc0e437d56d16e2d, 0xfc6569bb338f0c95, 0xfcc9185b4366e780, 0xfd0c169bdf3810f4, 0xfd10c998b2fbc643, 0xfd3f66f09bfb3628, 0xfe2733196d9457f7, 0xfe437046a420a2c5, 0xfe52d3d5f6d58aae, 0xfea520404dd8e7e6, 0xfea960cd249294c0, 0xfee70b741b7cb1fe, 0xff2b8b543c413b93, 0xff2d9513897d6916, 0xffeaff1de6cc435f, 0x4adf8950abd5e22b, 0x7598b348f20cea89, ],
    #                   [f'$/characters/{char_name}/textures/{char_name}_',f'$/characters/{char_name}/textures/',],
    #                   ['.txtr', 'c.txtr', '2.txtr', 'c2.txtr', 'reflected.txtr', 'r.txtr', 'i.txtr'], 1, False)
    # dictionary_attack_cpp(dictionary, [0xbd0bc908940a1a0c],
    #                   ['$/worlds/space/','$/worlds/space/!', '$/worlds/space/!space_', ],
    #                   ['/cooked/00_space_samusship.mrea','_world/cooked/00_space_samusship.mrea','_space/cooked/00_space_samusship.mrea','_ship/cooked/00_space_samusship.mrea',], 2, False)
    # dictionary_attack_cpp(dictionary, [0x64FDFA6D02457E1E,0xA6D70E2A6B147335],
    #                   [f'$/ai/statemachines2/{char_name}/{char_name}', f'$/ai/statemachines2/{char_name}/', f'$/ai/statemachines2/{char_name}',],
    #                   [f'.fsm2', '1.fsm2'], 2, False)
    # dictionary_attack_cpp(dictionary, [0x7C9F418A27B06BCF],
    #                   [f'$/characters/{char_name}/',f'$/characters/rundas/cooked/',f'$/cinematics/',f'$/cinematics/bountyhunters_',f'$/cinematics/corruption_of_samus_and_',f'$/cinematics/00_gfplanet_',],
    #                   [f'cooked/{anim_name}.ani', f'{anim_name}.ani', f'end/cooked/{anim_name}.ani'], 2, False)
    base_folder = '$/worlds/sp_planet/textures/'
    dictionary_attack_cpp(add_delimiters(world_words + ['chozo', 'steam', 'gf', 'sp', 'steamlord','steambot', 'tin', 'brass', 'tinbot', 'gel', 'fuelgel','fuel_gel', 'grapple', 'tile', 'np', 'cv', 'rp', 'cc', 'qs', 'cy', 'ts', 'kc', 'io', 'aj', 'ar','dh',], *'_'), [*fetch_unmatched_assets(['TXTR'])],
                      [base_folder, *[f'{base_folder}{p}_' for p in room_prefixes_strict], base_folder + 'e_', base_folder + 'pirate_', base_folder + 'sp_'],
                      [*tex_suffixes, *[f'{s}.txtr' for s in ('c_ben', 'c_tk', 'c_ef', 'mm', 'npc')]], 2, True)