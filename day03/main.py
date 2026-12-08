from itertools import combinations, permutations
from typing import Any
import paintbychar as pbc
import matplotlib.pyplot as plt
from pathlib import Path
from aoc import InputType, parse_file, Vector, timer, AOC_GREEN_RGB, \
    AOC_GOLD_RGB, AOC_BLUE_RGB, AOC_GOLD_HEX, create_mp4_from_images


@timer()
def part1(input_: InputType) -> int:
    data = parse_file(input_)
    all_rows, points = get_tree_points(data)
    squares = 0
    for row in all_rows:
        for a, b in combinations(row, 2):
            if a.x == b.x:
                continue
            diff = abs(a.x - b.x)
            corner_a = Vector(a.x, a.y+diff)
            corner_b = Vector(b.x, b.y+diff)
            if corner_a in points and corner_b in points:
                squares += 1

    return squares


def get_tree_points(data: list[str]) -> tuple[list[Any], set[Any]]:
    points = set()
    all_rows = []
    for i, row in enumerate(data):
        row_trees = set()
        for j, col in enumerate(row):
            if col == "#":
                points.add(Vector(j, i))
                row_trees.add(Vector(j, i))
        all_rows.append(row_trees)
    return all_rows, points


def is_square(polygon: tuple[Vector, Vector, Vector, Vector]) -> bool:
    a, b, c, d = polygon
    if len(set(polygon)) != 4:
        return False
    distances = [
        (a-b).length_squared(),
        (a-c).length_squared(),
        (a-d).length_squared(),
        (b-c).length_squared(),
        (b-d).length_squared(),
        (c-d).length_squared()
    ]
    distances.sort()
    return distances[0] > 0 and distances[0] == distances[1] == distances[2] == distances[3] and distances[4] == distances[5]


def build_field(imax, jmax, trees: set[Vector], notable: set[Vector] = None) -> str:
    if notable is None:
        notable = set()
    cols = []
    for i in range(jmax):
        row = ""
        for j in range(imax):
            if Vector(j, i) in trees:
                if Vector(j, i) in notable:
                    row += "*"
                else:
                    row += "#"
            else:
                row += "."
        cols.append(row)
    return "\n".join(cols)


@timer()
def part2(input_: InputType) -> int:
    data = parse_file(input_)#
    imax = len(data[0])
    jmax = len(data)
    all_rows, points = get_tree_points(data)
    squares = 0
    squares_found = set()
    checked = set()
    field = build_field(imax, jmax, points)
    img = pbc.string_to_image(field,
                              value_colors={'.': (0,0,0),
                                            '#': AOC_GREEN_RGB},
                              background_color=AOC_BLUE_RGB,
                              render_style=pbc.RenderStyle.COLORED_TEXT)
    width, height = img.size
    dpi = 100
    fig, ax = plt.subplots(
        figsize=(width / dpi, height / dpi),
        dpi=dpi
    )
    ax.axis('off')

    ax.imshow(img, extent=(0, imax, jmax, 0), origin='upper')
    ax.set_xlim(imax, 0)
    ax.set_ylim(0, jmax)
    fig.tight_layout()
    for point in points:
        for other in points:
            if point == other:
                continue
            if (point, other) in checked or (other, point) in checked:
                continue
            checked.add((point, other))
            diff1 = other - point
            diff2 = point - other
            for diff in [diff1, diff2]:
                corner_a = point + Vector(-diff.y, diff.x)
                if corner_a in points:
                    corner_b = other + Vector(-diff.y, diff.x)
                    if corner_b in points:
                        if any([tuple(perm) in squares_found
                                for perm in permutations([point,
                                                          other,
                                                          corner_a,
                                                          corner_b])]):
                            continue
                        squares += 1
                        squares_found.add((point, other, corner_a, corner_b))
                        #field = build_field(imax, jmax, points, notable={point, other, corner_a, corner_b})
                        #img = pbc.string_to_image(field,
                        #                          value_colors={'.': (0,0,0),
                        #                                        '#': AOC_GREEN_RGB,
                        #                                        '*': AOC_GOLD_RGB},
                        #                          background_color=AOC_BLUE_RGB,
                        #                          render_style=pbc.RenderStyle.COLORED_TEXT)

                        line, = ax.plot([point.x+.5, other.x+.5, corner_b.x+.5, corner_a.x+.5, point.x+.5],
                                [point.y+.5, other.y+.5, corner_b.y+.5, corner_a.y+.5, point.y+.5],
                                color=AOC_GOLD_HEX, linewidth=2)
                        fig.savefig(f"dataviz/part2_square_{squares:04}.png", dpi=100)
                        print(f'saved dataviz/part2_square_{squares:04}.png')
                        line.remove()
                        #ax.cla()
    return squares



if __name__ == "__main__":
    images = list(Path('./dataviz').glob('*.png'))
    create_mp4_from_images(images, './dataviz/day3part2.mp4',
                           duration=30)
    #for input_type in [InputType.INPUT]:
    #    print(f'Input type: {input_type.name}')
    #    print(f'Part 1: {part1(input_type)}')
    #    print(f'Part 2: {part2(input_type)}')

