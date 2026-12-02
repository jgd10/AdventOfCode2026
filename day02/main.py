from collections import deque, Counter
from aoc import InputType, parse_file


def find_waypoint_distances():
    waypoints = 'roygbv'
    distances = {}
    for d, wp in enumerate(waypoints):
        relative_waypoints = waypoints[d:] + waypoints[:d]
        for np in relative_waypoints:
            distance = abs(relative_waypoints.index(np) - relative_waypoints.index(wp))
            distances[(wp, np)] = distance if distance != 0 else 6
    return distances


def part2(input_: InputType) -> int:
    data = parse_file(input_)
    waypoints = 'roygbv'
    waypoints_r = ''.join(reversed(waypoints))
    if input_ in [InputType.EXAMPLE, InputType.EXAMPLE2, InputType.EXAMPLE3, InputType.EXAMPLE4]:
        path = data[1]
    else:
        path = data[0]
    optimal_order = {}
    for d, c in enumerate(waypoints):
        dq = deque(waypoints_r)
        dq.rotate(d+1)
        wp_temp = ''.join(dq)
        optimal_order[c] = wp_temp
    distances = find_waypoint_distances()
    start = 'r'
    total = 0
    chars = Counter(path)
    chars[start] += 1
    while chars:
        for char in optimal_order[start]:
            if char in chars:
                break
        count = chars[char]
        if start == char:
            dist = distances[(start, char)] * (count - 1)
            del (chars[char])
        else:
            dist = distances[(start, char)]
        start = char
        total += dist
    return total


def part1(input_: InputType) -> int:
    data = parse_file(input_)
    distances = find_waypoint_distances()
    start = 'r'
    total = 0
    for char in data[0]:
        dist = distances[(start, char)]
        start = char
        total += dist
    return total


if __name__ == "__main__":
    for example in [InputType.EXAMPLE, InputType.EXAMPLE2, 
                    InputType.EXAMPLE3, InputType.EXAMPLE4,
                    InputType.INPUT]:
        print(f'Input: {example}')
        print(f'Part 1: {part1(example)}')
        print(f'Part 2: {part2(example)}')
