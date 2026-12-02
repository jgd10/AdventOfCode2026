from collections import deque, Counter
from pathlib import Path

from aoc import InputType, parse_file, create_mp4_from_images
import paintbychar as pbc
import matplotlib.pyplot as plt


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


def visualize(path, index, distances, input_: InputType):
    p = path[:index] + 'w' + path[index + 1:]
    if len(p) > 50:
        p = add_newlines(p, 50)
    img = pbc.string_to_image(p, value_colors={'r': (255, 0, 0),
                                               'o': (255, 165, 0),
                                               'y': (255, 255, 0),
                                               'g': (0, 255, 0),
                                               'b': (0, 0, 255),
                                               'v': (128, 0, 128),
                                               'w': (144, 238, 144)})

    fig, (ax1, ax2) = plt.subplots(
        2, 1,
        figsize=(5, 4),
        height_ratios=[2, 1]
    )
    ax1.imshow(img)
    ax1.axis('off')

    ax2.plot([i for i in range(index+1)], distances, color='#90EE90')
    ax2.set_xlabel('Index')
    ax2.set_ylabel('Distance')
    ax2.set_xlim([0, len(p)])
    fig.tight_layout()
    fig.savefig(f'./dataviz/visualization_{input_}_{index:04}.png')
    plt.close(fig)


def add_newlines(text, n=10):
    return '\n'.join(text[i:i+n] for i in range(0, len(text), n))


def part1(input_: InputType) -> int:
    data = parse_file(input_)
    distances = find_waypoint_distances()
    dist_list = []
    start = 'r'
    total = 0
    for i, char in enumerate(data[0]):
        dist = distances[(start, char)]
        start = char
        total += dist
        dist_list.append(total)
        visualize(data[0], i, dist_list, input_)
    return total


if __name__ == "__main__":
    for example in [InputType.EXAMPLE, InputType.EXAMPLE2, 
                    InputType.EXAMPLE3, InputType.EXAMPLE4,
                    InputType.INPUT]:
        print(f'Input: {example}')
        print(f'Part 1: {part1(example)}')
        print(f'Part 2: {part2(example)}')

    #images = sorted(Path('./dataviz').glob('visualization_InputType.INPUT_*.png'))
    #create_mp4_from_images(images, './dataviz/day02_part1.mp4',
    #                       duration=10)
