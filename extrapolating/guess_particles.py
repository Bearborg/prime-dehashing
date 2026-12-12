import os
import re
import itertools
from typing import Set, Dict, List
from extrapolating.update_if_matched import update_if_matched, MatchType


def guess_particles(res_dict: Dict[int, str], deep_search: bool = False, room_search: bool = False):
    """
    Attempts to match several types of particle effect files by testing if known particle filenames were reused in other
    particle effect folders. Optionally, the deep_search parameter will attempt fuzzy matching by adding/removing digits
    and other common suffixes (this is disabled by default, as it can be very slow and generates many false positives).

    Due to a high rate of false positives, this function does not automatically add matches to the DB, and treats them
    only as potentially correct.

    :param res_dict: A dict of integer hashes to string filenames. Non-matching filenames should be suffixed with "!!".
    :param deep_search: A boolean determining whether to use computationally costlier matching techniques.
    :param room_search: A boolean determining whether to try guessing room directories.
    :return: Number of newly-added filename matches, as an int.
    """
    print("Checking particles...")
    matched = 0

    world_lookup: Dict[str, List[str]] = {
        '!Crater_Master': ['$/Effects/particles/crater/',],
        '!IceWorld': ['$/Effects/particles/ice/',],
        '!Intro_Master': ['$/Effects/particles/intro/',],
        '!Mines_Master': ['$/Effects/particles/mines/',],
        '!Lava_Master': ['$/Effects/particles/overworld/','$/Effects/particles/lava/',],
        '!Over_Master': ['$/Effects/particles/overworld/','$/Effects/particles/intro/','$/Effects/particles/introunderwater/',],
        '!RuinsWorld': ['$/Effects/particles/ruins/',],
    }
    part_folders: Set[str] = set()
    part_folders.update([
        '$/Effects/particles/cinematics/SpaceBootsPickUp',
        '$/Effects/particles/enemy_weapons',
        '$/Effects/particles/enemy_weapons/pirates',
        '$/Effects/particles/FluidSplashes',
        '$/Effects/particles/FluidSplashes/Splashes',
        '$/Effects/particles/pyro',
        '$/Effects/particles/ruins',
        '$/Effects/particles/ruins/Group01/A',
        '$/Effects/particles/ruins/Group02/A',
        '$/Effects/particles/ruins/Group02/B',
        '$/Effects/particles/mines',
        '$/Effects/particles/overworld',
        '$/Effects/particles/lava',
        '$/Effects/particles/crater',
        '$/Effects/particles/introunderwater',
        '$/Effects/particles/intro_underwater',
        '$/Effects/particles/introunder',
        '$/Effects/particles/intro_under',
        '$/Effects/particles/characters/Burrower',
        '$/Effects/particles/characters/Burrowers',
        '$/Effects/particles/enemy_weapons/Burrower',
        '$/Effects/particles/enemy_weapons/Burrowers',
        '$/Effects/particles/characters/garganBeetleBeta',
        '$/Effects/particles/characters/garganBeetle_Beta',
        '$/Effects/particles/characters/FireFlea',
        '$/Effects/particles/characters/FireFlee',
        '$/Effects/particles/characters/Fire_Flea',
        '$/Effects/particles/characters/Fire_Flee',
        '$/Effects/particles/characters/Geemer',
        '$/Effects/particles/characters/Lumigek',
        '$/Effects/particles/characters/PuddleToad',
        '$/Effects/particles/characters/Puddle_Toad',
        '$/Effects/particles/characters/PuddleToadGamma',
        '$/Effects/particles/characters/Puddle_Toad_Gamma',
        '$/Effects/particles/characters/Puffer',
        '$/Effects/particles/characters/Ripper',
        '$/Effects/particles/characters/Scarab',
        '$/Effects/particles/characters/Scarabs',
        '$/Effects/particles/characters/Seedling',
        '$/Effects/particles/characters/Seedlings',
        '$/Effects/particles/enemy_weapons/Seedling',
        '$/Effects/particles/enemy_weapons/Seedlings',
        '$/Effects/particles/enemy_weapons/Sova',
        '$/Effects/particles/enemy_weapons/Sovas',
        '$/Effects/particles/characters/Sova',
        '$/Effects/particles/characters/Sovas',
        '$/Effects/particles/characters/WarWasp',
        '$/Effects/particles/characters/WarWasps',
        '$/Effects/particles/characters/War_Wasp',
        '$/Effects/particles/characters/War_Wasps',
        '$/Effects/particles/characters/Wasp',
        '$/Effects/particles/characters/Wasps',
        '$/Effects/particles/characters/Zoomer',
        '$/Effects/particles/characters2/Grenchler/work',
        '$/Effects/particles/characters2/Ing/work',
        '$/Effects/particles/characters2/Ings/work',
        '$/Effects/particles/characters2/MinorIng/work',
        '$/Effects/particles/characters2/MediumIng/work',
        '$/Effects/particles/characters2/BabyMetroid/work',
        '$/Effects/particles/characters2/Blogg/work',
        '$/Effects/particles/characters2/Brizgee/work',
        '$/Effects/particles/characters2/Crystallite/work',
        '$/Effects/particles/characters2/Crystalite/work',
        '$/Effects/particles/characters2/DarkSamus/work',
        '$/Effects/particles/characters2/Dark_Samus/work',
        '$/Effects/particles/characters2/DarkTrooper/work',
        '$/Effects/particles/characters2/DarkTroopers/work',
        '$/Effects/particles/characters2/Dark_Trooper/work',
        '$/Effects/particles/characters2/Dark_Troopers/work',
        '$/Effects/particles/characters2/DeathEye/work',
        '$/Effects/particles/characters2/Death_Eye/work',
        '$/Effects/particles/characters2/Kralee/work',
        '$/Effects/particles/characters2/Krokus/work',
        '$/Effects/particles/characters2/Krocuss/work',
        '$/Effects/particles/characters2/Luminoth/work',
        '$/Effects/particles/characters2/Lumite/work',
        '$/Effects/particles/characters2/Metaree/work',
        '$/Effects/particles/characters2/Octopede/work',
        '$/Effects/particles/characters2/Octapede/work',
        '$/Effects/particles/characters2/Octapede/work',
        '$/Effects/particles/characters2/Pillbug/work',
        '$/Effects/particles/characters2/Pill_bug/work',
        '$/Effects/particles/characters2/PlantScarabSwarm/work',
        '$/Effects/particles/characters2/Plant_Scarab_Swarm/work',
        '$/Effects/particles/characters2/PuddleSpore/work',
        '$/Effects/particles/characters2/Puddle_Spore/work',
        '$/Effects/particles/characters2/Puffer/work',
        '$/Effects/particles/characters2/Rezbit/work',
        '$/Effects/particles/characters2/Sandworm/work',
        '$/Effects/particles/characters2/Shredder/work',
        '$/Effects/particles/characters2/Skiff/work',
        '$/Effects/particles/characters2/Splinter/work',
        '$/Effects/particles/characters2/Splinters/work',
        '$/Effects/particles/characters2/Splitter/work',
        '$/Effects/particles/characters2/Sporb/work',
        '$/Effects/particles/characters2/StoneToad/work',
        '$/Effects/particles/characters2/Stone_Toad/work',
        '$/Effects/particles/characters2/SwimmerSwarm/work',
        '$/Effects/particles/characters2/Swimmer_Swarm/work',
        '$/Effects/particles/characters2/UnseenShrieker/work',
        '$/Effects/particles/characters2/Unseen_Shrieker/work',
        '$/Effects/particles/characters2/UnseenShriek/work',
        '$/Effects/particles/characters2/Unseen_Shriek/work',
        '$/Effects/particles/characters2/WallWalker/work',
        '$/Effects/particles/characters2/Wall_Walker/work',
        '$/Effects/particles/characters2/WarWasp/work',
        '$/Effects/particles/characters2/War_Wasp/work',
        '$/Effects/particles/characters2/WispTentacle/work',
        '$/Effects/particles/characters2/Wisp_Tentacle/work',
        '$/Effects/particles/characters2/MysteryFlyer/work',
        '$/Effects/particles/characters2/Mystery_Flyer/work',
        '$/Effects/particles/sam_weapon/beam/power',
        '$/Effects/particles/sam_weapon/missile',
        '$/Effects/particles/sam_weapon/missile/explosion',
        '$/Effects/particles/sam_weapon/missile/elem',
        '$/Effects/particles/sam_weapon/missile/elements',
        '$/Effects/particles/sam_weapon/missile/elements/missilea',
        '$/Effects/particles/sam_weapon/missile/elements/missileb',
        '$/Effects/particles/sam_weapon/bomb/elements/bomba',
        '$/Effects/particles/sam_weapon/bomb/elements/bombc',
        '$/Effects/particles/sam_weapon/bomb/elements/bombd',
        '$/Effects/particles/sam_weapon/bomb/elements/bomb',
        '$/Effects/particles/sam_weapon/bomb'
        '$/Effects/particles/sam_weapon/bomb/elements',
        '$/Effects/particles/sam_weapon/bomb/elements/bombb/bombend',
        '$/Effects/particles/sam_weapon/bomb/elements/bombb/explode',
        '$/Effects/particles/sam_weapon/beam/power/elem',
        '$/Effects/particles/sam_weapon/beam/phazon',
        '$/Effects/particles/sam_weapon/beam/phazon/elem',
        '$/Effects/particles/sam_weapon/beam/phason',
        '$/Effects/particles/sam_weapon/beam/phason/elem',
        '$/Effects/particles/sam_weapon/beam/plasma',
        '$/Effects/particles/sam_weapon/beam/plasma/elem',
        '$/Effects/particles/sam_weapon/beam/plasma/2ndaryfx',
        '$/Effects/particles/sam_weapon/beam/wave',
        '$/Effects/particles/sam_weapon/beam/wave/elem',
        '$/Effects/particles/sam_weapon/beam/wave/2ndaryfx',
        '$/Effects/particles/sam_weapon/beam/ice/2ndaryfx',
        '$/Effects/particles/sam_weapon/icecombo',
        '$/Effects/particles/sam_weapon/grapple',
    ])
    part_folders.update([f'{pref}Group{num:02}/{a}' for pref, num, a in itertools.product(itertools.chain(*world_lookup.values()), range(1,11), 'ABCD')])
    part_names: Set[str] = set()
    part_names.update([
        'pollen.gpsm.part',
        'pollen1.gpsm.part',
        'int1.gpsm.part',
        'fa___2____xf.gpsm.part',
        'hblastsnow.gpsm.part',
        'IntOoze.gpsm.part',
        'Vortex.gpsm.part',
        'Vortex1.gpsm.part',
        'Leech11.crsm.crsc',
    ])
    alpha_num = set()
    alpha_num.update([*'abcdefxy'])
    for i in range(10):
        for x in ['', *'abcdefxy']:
            alpha_num.add(f'{i}{x}')
            alpha_num.add(f'0{i}{x}')

    for key in res_dict:
        if res_dict[key][-4:].lower() in ['part', 'swhc', 'elsc', 'wpsc', 'crsc', 'dpsc']:
            part_folder, part_name = os.path.split(res_dict[key])
            part_folders.add(part_folder)
            if part_folder.lower().endswith('/work'):
                part_folders.add(part_folder[:-5])
            part_names.add(part_name)
            part_names.add(part_name[:-10] + '.crsm.crsc')
            part_names.add(part_name[:-10] + '.wpsm.wpsc')
            part_names.add(part_name[:-10] + '_small.gpsm.part')
            part_names.add(part_name[:-10] + '_echo.gpsm.part')
            part_names.add(part_name[:-10] + '_echo.wpsm.wpsc')
            part_names.add(part_name[:-10] + '_low.gpsm.part')
            if deep_search:
                part_folders.add(part_folder + '/elem')
                part_folders.add(part_folder + '/elements')
                if 'characters' in part_folder.lower():
                    part_folders.add(part_folder + '/GibElements')
                if part_name[-11].isdigit() or part_name[-12].isdigit():
                    end = -11
                    for i in [-11, -12, -13]:
                        if len(part_name) > abs(i) and part_name[i].isdigit():
                            end = i
                    part_names.update([part_name[:end] + n + part_name[-10:] for n in alpha_num])
                    part_names.add(part_name[:end] + part_name[-10:])
                else:
                    part_names.update([part_name[:-10] + n + part_name[-10:] for n in alpha_num])
        elif res_dict[key][-4:] in ['mrea'] and room_search:
            name_parts = res_dict[key].split('/')
            world = name_parts[-3]
            room_name = name_parts[-1][:-5]
            if world in world_lookup:
                room_names = {room_name}
                room_parts = room_name.split('_')
                if len(room_parts) > 1:
                    room_names.add(f'{room_parts[0]}_{room_parts[1]}')
                    room_names.add(f'{room_parts[0]}{room_parts[1]}')
                    room_names.add(f'{room_parts[0][1:]}_{room_parts[1]}')
                    room_names.add(f'{room_parts[0][-1]}_{room_parts[1]}')
                    room_names.add(f'{room_parts[0][1:]}{room_parts[1]}')
                    room_names.add(f'{room_parts[0][-1]}{room_parts[1]}')
                    room_names.add(f'{room_parts[-1]}')
                if len(room_parts) > 2:
                    room_names.add(f'{room_parts[0]}_{room_parts[2]}')
                    room_names.add(f'{room_parts[0]}{room_parts[2]}')
                    room_names.add(f'{room_parts[0][1:]}_{room_parts[2]}')
                    room_names.add(f'{room_parts[0][1:]}{room_parts[2]}')
                    room_names.add(f'{room_parts[0][-1]}_{room_parts[2]}')
                    room_names.add(f'{room_parts[0][-1]}{room_parts[2]}')
                for path in world_lookup[world]:
                    for room in room_names:
                        part_folders.add(path + room)
                        # part_folders.add('$/Effects/particles/cinematics/' + room)
        # elif re.search(r'\$(?:/Worlds2)?/Animated_?Objects/.*/cooked/', res_dict[key]):
        #     part_folder = res_dict[key][:res_dict[key].find('cooked/')] + 'particle'
        #     part_folders.add(part_folder)

    for folder in sorted(part_folders):
        for part in sorted(part_names):
            commit = False #r'/RuinWorld/' in folder
            match_type = update_if_matched(f'{folder}/{part}', part[-5:] + "!!", res_dict, commit)
            if match_type == MatchType.NewMatch and commit:
                matched += 1

    return matched
