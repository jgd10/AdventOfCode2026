import re
from aoc import (InputType, parse_file, chunk_string, chunk_list, timer,
                 RED, ORANGE, YELLOW, GREEN, BLUE, VIOLET, GRAY, AOC_BLUE_RGB)
from fnmatch import fnmatchcase
from itertools import product, chain
import functools
import paintbychar as pbc



COMMANDS = ['r', 'o', 'y', 'g', 'b', 'v']


def find_shortest_substring(s):
    for i in range(2, len(s) + 1):
        substring = s[:i]
        repeats = len(s) // len(substring)
        remainder = s.replace(substring*repeats, '')

        if remainder and remainder in substring:
            return substring, repeats
    return s, 1


def wildcard_match(a: str, b: str) -> bool:
    if len(a) > len(b):
        a = a[:len(b)]
    return len(a) == len(b) and all(
        x == y or x == '?' or y == '?'
        for x, y in zip(a, b)
    )


def check_command_for_block(block: str, count: int) -> int:
    command = block[:count]
    for chunk in chunk_string(block, len(command)):
        if wildcard_match(command, chunk):
            continue
        else:
            count += 1
            break
    return count


def find_minimum_command_for_barcode(block: str) -> int:
    rows = []
    count = 0
    for b in block:
        count += 1
        if b == '?':
            continue
        else:
            break
    old_count = 0
    while count != old_count:
        old_count = count
        rows.append(block[:count])
        count = check_command_for_block(block, count)
    field = '\n'.join(rows)
    img = pbc.string_to_image(field, value_colors={'r': RED,
                                                   'o': ORANGE,
                                                   'y': YELLOW,
                                                   'g': GREEN,
                                                   'b': BLUE,
                                                   'v': VIOLET,
                                                   '?': AOC_BLUE_RGB},
                              background_color=AOC_BLUE_RGB)
    pbc.save_image(img, 'dataviz/field.png')
    return count


@functools.cache
def command_works(block: str, command: str) -> int:
    block = [b for b in block]
    command = [c for c in command]
    chunks = chunk_list(block, len(command))
    for chunk in chunks:
        if fnmatchcase(''.join(command[:len(chunk)]), ''.join(chunk)):
            continue
        return 9999
    return len(command)


@functools.cache
def find_minimum_command_for_block(block: str) -> int:
    commands_to_work_with = {b for b in block if b != '?'}
    if not commands_to_work_with:
        return 1
    commands = (
        ''.join(p)
        for p in chain.from_iterable(
            product(commands_to_work_with, repeat=i)
            for i in range(1, len(block) + 1)
        )
    )
    min_length = len(block)
    for cmd in commands:
        min_length = min(min_length, command_works(block, cmd))
    return min_length


@functools.cache
def find_minimum_for_barcode(barcode: str) -> int:
    barcode = barcode.strip('?')
    if len(barcode) == 0:
        return 1
    if '?' in barcode and len(set(barcode)) == 1:
        return 1
    if '?' not in barcode and len(set(barcode)) == 1:
        return 1

    entries = [b for b in barcode]
    if len(entries) in [0, 1]:
        return 1
    if len(set(entries)) == 1:
        return 1
    blocks = re.split(r'\?+', barcode)
    counter = 0
    for block in blocks:
        counter += find_minimum_command_for_block(block)
    gaps = len(blocks) - 1
    return gaps + counter


@timer()
def part1(input_: InputType) -> int:
    data = parse_file(input_)
    counter = 0
    for barcode in data:
        barcode = barcode.strip('?')
        count = find_minimum_command_for_block(barcode)
        counter += count
    return counter


@timer()
def part2(input_: InputType) -> int:
    data = parse_file(input_)
    barcode = ''.join(data)
    return find_minimum_command_for_barcode(barcode)


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
