import json
import string
from typing import Dict

from utils.crc32 import remove_suffix
from extrapolating.update_if_matched import update_if_matched, MatchType
import os
import itertools

def guess_adjacent_files(res_dict, deep_search=False):
    """
    Attempts to match any files that are named identically to a nearby file, but with a different file extension.

    :param res_dict: A dict of integer hashes to string filenames. Non-matching filenames should be suffixed with "!!".
    :param deep_search: Whether to perform a deep search.
    :return: Number of newly-added filename matches, as an int.
    """
    print("Checking adjacent files...")
    matched = 0

    matched_files = dict()
    unmatched_files = dict()

    for key in res_dict:
        filename, ext = os.path.splitext(res_dict[key])
        if len(os.path.splitext(filename)[1]) == 5:
            filename, ext2 = os.path.splitext(filename)
            ext = ext2 + ext
        if not res_dict[key].endswith('!!'):
            hash_without_ext = remove_suffix(key, ext)
            if hash_without_ext not in matched_files:
                matched_files[hash_without_ext] = filename
            elif matched_files[hash_without_ext].lower() != filename.lower():
                print(f'Collision: "{matched_files[hash_without_ext]}" != "{filename}"')
            if filename[-2] in string.digits and filename[-1] not in string.digits:
                hash_without_ext = remove_suffix(hash_without_ext, filename[-1])
                filename = filename[:-1]
                if hash_without_ext not in matched_files:
                    matched_files[hash_without_ext] = filename
            while filename[-1] in string.digits + '_':
                hash_without_ext = remove_suffix(hash_without_ext, filename[-1])
                filename = filename[:-1]
                if hash_without_ext not in matched_files:
                    matched_files[hash_without_ext] = filename
            if filename.lower().endswith('_bound'):
                hash_without_ext = remove_suffix(hash_without_ext, '_bound')
                filename = filename[:-6]
                if hash_without_ext not in matched_files:
                    matched_files[hash_without_ext] = filename
        else:
            unmatched_files[key] = res_dict[key]
            # for num in string.digits:
            #     unnumbered = remove_suffix(key, num + ext)
            #     if unnumbered not in unmatched_files:
            #         unmatched_files[unnumbered] = filename + num + ext
            #     else:
            #         print(hex(key), res_dict[key], unmatched_files[unnumbered])

    for key in unmatched_files:
        filename, ext = os.path.splitext(unmatched_files[key][:-2])
        if len(os.path.splitext(filename)[1]) == 5:
            filename, ext2 = os.path.splitext(filename)
            ext = ext2 + ext
        if __name__ == '__main__':
            big = [p + word.strip().lower() + s for p in ["", "_"] for word in open(r'../word_lists/filtered_tex_names.txt', 'r').read().split('\n') for s in ['',]]
        else:
            big = []
        for suf in [''] + ['_collision', 'collision'] + ['_bound'] + ['_dark'] + [*'0123456789abcdefxyz'] + big:
            hash_without_ext = remove_suffix(key, suf + ext.lower())
            if hash_without_ext in matched_files:

                match_type = update_if_matched(f"{matched_files[hash_without_ext]}{suf}{ext}", ext + "!!", res_dict)
                if match_type == MatchType.NewMatch:
                    matched += 1
        if deep_search:
            for suf in [''] + list(itertools.chain(*[[pref, f'_{pref}', f' {pref}'] for pref in ['collision', 'bound', 'xray', '10','11',] + [*'0123456789abcdefxyz']])):
                hash_without_ext = remove_suffix(key, suf + ext.lower())
                if hash_without_ext in matched_files:
                    update_if_matched(f"{matched_files[hash_without_ext]}{suf}{ext}", ext + "!!", res_dict, False)

    return matched

if __name__ == '__main__':
    resource_file = r'../output_json/mp_resource_names.json'
    resource_obj = json.load(open(resource_file, 'r'))
    res_dict: Dict[int, str] = {int(resource_obj[path], 16): path for path in resource_obj}
    guess_adjacent_files(res_dict, True)