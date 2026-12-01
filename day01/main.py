from collections import Counter
from aoc import InputType, parse_file
import math


def count_and_sort(data: list[str], reverse: bool) -> list[tuple[int, int]]:
    nums = [int(item) for item in data]
    counts = Counter(nums)
    counts = [(k, v) for k, v in counts.items()]
    ordered_counts = sorted(counts, key=lambda x: x[1], reverse=reverse)
    return ordered_counts


def part1(input_: InputType) -> int:
    data = parse_file(input_)
    ordered_counts = count_and_sort(data, reverse=True)
    return math.prod([x[0] for x in ordered_counts[:3]])


def part2(input_: InputType) -> int:
    data = parse_file(input_)
    ordered_counts = count_and_sort(data, reverse=False)
    return math.prod([x[0] for x in ordered_counts[:3]])


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
