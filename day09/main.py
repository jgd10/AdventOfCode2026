from typing import Any

from aoc import InputType, parse_file, Point, Direction, AOC_BLUE_RGB
from enum import IntEnum
import paintbychar as pbc


class Connector(IntEnum):
    UNASSIGNED = 0
    HORIZONTAL = 1
    VERTICAL = 2
    F = 3
    L = 4
    J = 5
    I7 = 6
    BLOCKAGE = 7
    OPEN = 8
    CONNECTION = 9
    T = 10
    I = 11
    E = 12
    I3 = 13
    X = 14


def build_board(data: list[str]) -> dict[Point, Connector]:
    board = {}
    for j, line in enumerate(data):
        for i, char in enumerate(line):
            p = Point(i, j)
            match char:
                case '#':
                    board[p] = Connector.BLOCKAGE
                case '.':
                    board[p] = Connector.OPEN
                case '-':
                    board[p] = Connector.HORIZONTAL
                case '|':
                    board[p] = Connector.VERTICAL
                case 'F':
                    board[p] = Connector.F
                case 'L':
                    board[p] = Connector.L
                case 'J':
                    board[p] = Connector.J
                case '7':
                    board[p] = Connector.I7
                case _:
                    raise ValueError(f'Unknown character: {char}')
    return board


def board_cost(board: dict[Point, Connector]) -> int:
    cost = 0
    for p, connector in board.items():
        match connector:
            case Connector.BLOCKAGE:
                base = 0
            case Connector.OPEN:
                base = 0
            case Connector.HORIZONTAL:
                base = 3
            case Connector.VERTICAL:
                base = 2
            case Connector.F:
                base = 5
            case Connector.L:
                base = 11
            case Connector.J:
                base = 13
            case Connector.I7:
                base = 7
            case _:
                raise ValueError(f'Unknown character: {p.id}')
        cost += base * (1 + p.x*1000 + p.y)
    return cost


def infer_board_connectors(board: dict[Point, Connector]) -> dict[Point, Connector]:
    new_board = {}
    points = set(board.keys())
    for p, connector in board.items():
        if connector != Connector.OPEN:
            new_board[p] = connector
            continue
        elif connector == Connector.OPEN:
            # Check neighbors
            minimised_news_connectors = get_minimised_news_neighbors(board,p, points)

            match minimised_news_connectors:
                # N - E - W - S
                case [Connector.BLOCKAGE, Connector.CONNECTION, Connector.CONNECTION, Connector.BLOCKAGE] \
                     | [Connector.OPEN, Connector.CONNECTION, Connector.CONNECTION, Connector.OPEN] \
                     | [Connector.OPEN, Connector.CONNECTION, Connector.CONNECTION, Connector.BLOCKAGE] \
                     | [Connector.BLOCKAGE, Connector.CONNECTION, Connector.CONNECTION, Connector.OPEN] \
                     | [Connector.BLOCKAGE, Connector.OPEN, Connector.CONNECTION, Connector.BLOCKAGE] \
                     | [Connector.BLOCKAGE, Connector.CONNECTION, Connector.OPEN, Connector.BLOCKAGE] \
                     | [Connector.BLOCKAGE, Connector.OPEN, Connector.OPEN, Connector.BLOCKAGE] :
                    new_board[p] = Connector.HORIZONTAL
                    continue
                case [Connector.CONNECTION, Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.CONNECTION] \
                     | [Connector.CONNECTION, Connector.OPEN, Connector.OPEN, Connector.CONNECTION] \
                     | [Connector.CONNECTION, Connector.BLOCKAGE, Connector.OPEN, Connector.CONNECTION] \
                     | [Connector.CONNECTION, Connector.OPEN, Connector.BLOCKAGE, Connector.CONNECTION] \
                     | [Connector.OPEN, Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.OPEN] \
                     | [Connector.CONNECTION, Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.OPEN]\
                     | [Connector.OPEN, Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.CONNECTION]:
                    new_board[p] = Connector.VERTICAL
                    continue
                case [Connector.CONNECTION, Connector.CONNECTION, Connector.BLOCKAGE, Connector.BLOCKAGE] \
                     | [Connector.CONNECTION, Connector.CONNECTION, Connector.OPEN, Connector.OPEN] \
                     | [Connector.CONNECTION, Connector.CONNECTION, Connector.OPEN, Connector.BLOCKAGE] \
                     | [Connector.CONNECTION, Connector.CONNECTION, Connector.BLOCKAGE, Connector.OPEN]\
                     | [Connector.OPEN, Connector.CONNECTION, Connector.BLOCKAGE, Connector.BLOCKAGE] \
                     | [Connector.CONNECTION, Connector.OPEN, Connector.BLOCKAGE, Connector.BLOCKAGE] \
                     | [Connector.OPEN, Connector.OPEN, Connector.BLOCKAGE, Connector.BLOCKAGE]:
                    new_board[p] = Connector.L
                    continue
                case [Connector.CONNECTION, Connector.BLOCKAGE, Connector.CONNECTION, Connector.BLOCKAGE] \
                     | [Connector.CONNECTION, Connector.OPEN, Connector.CONNECTION, Connector.OPEN] \
                     | [Connector.CONNECTION, Connector.BLOCKAGE, Connector.CONNECTION, Connector.OPEN] \
                     | [Connector.CONNECTION, Connector.OPEN, Connector.CONNECTION, Connector.BLOCKAGE] \
                     | [Connector.CONNECTION, Connector.BLOCKAGE, Connector.OPEN, Connector.BLOCKAGE]\
                     | [Connector.OPEN, Connector.BLOCKAGE, Connector.CONNECTION, Connector.BLOCKAGE]\
                     | [Connector.OPEN, Connector.BLOCKAGE, Connector.OPEN, Connector.BLOCKAGE]:
                    new_board[p] = Connector.J
                    continue
                case [Connector.BLOCKAGE, Connector.CONNECTION, Connector.BLOCKAGE, Connector.CONNECTION] \
                     | [Connector.OPEN, Connector.CONNECTION, Connector.OPEN, Connector.CONNECTION] \
                     | [Connector.BLOCKAGE, Connector.CONNECTION, Connector.OPEN, Connector.CONNECTION] \
                     | [Connector.OPEN, Connector.CONNECTION, Connector.BLOCKAGE, Connector.CONNECTION] \
                     | [Connector.BLOCKAGE, Connector.OPEN, Connector.BLOCKAGE, Connector.CONNECTION] \
                     | [Connector.BLOCKAGE, Connector.CONNECTION, Connector.BLOCKAGE, Connector.OPEN] \
                     | [Connector.BLOCKAGE, Connector.OPEN, Connector.BLOCKAGE, Connector.OPEN]:
                    new_board[p] = Connector.F
                    continue
                case [Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.CONNECTION, Connector.CONNECTION] \
                     | [Connector.OPEN, Connector.OPEN, Connector.CONNECTION, Connector.CONNECTION] \
                     | [Connector.BLOCKAGE, Connector.OPEN, Connector.CONNECTION, Connector.CONNECTION] \
                     | [Connector.OPEN, Connector.BLOCKAGE, Connector.CONNECTION, Connector.CONNECTION] \
                     | [Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.OPEN, Connector.CONNECTION] \
                     | [Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.CONNECTION, Connector.OPEN] \
                     | [Connector.BLOCKAGE, Connector.BLOCKAGE, Connector.OPEN, Connector.OPEN]:
                    new_board[p] = Connector.I7
                    continue
                case _:
                    new_board[p] = Connector.OPEN
                    continue
    return new_board


def get_minimised_news_neighbors(board: dict[Point, Connector], p: Point, points) -> list[
    Any]:
    news_neighbors = p.points_in_directions(
        [Direction.N, Direction.E, Direction.W, Direction.S])
    news_connectors = [board[n] if n in points else Connector.BLOCKAGE
                       for n in news_neighbors]

    minimised_news_connectors = []
    for d, n in zip([Direction.N, Direction.E, Direction.W, Direction.S],
                    news_connectors):
        match d:
            case Direction.N:
                if n in [Connector.HORIZONTAL, Connector.J, Connector.L,
                         Connector.BLOCKAGE]:
                    minimised_news_connectors.append(Connector.BLOCKAGE)
                elif n == Connector.OPEN:
                    minimised_news_connectors.append(Connector.OPEN)
                else:
                    minimised_news_connectors.append(Connector.CONNECTION)
            case Direction.E:
                if n in [Connector.VERTICAL, Connector.F, Connector.L,
                         Connector.BLOCKAGE]:
                    minimised_news_connectors.append(Connector.BLOCKAGE)
                elif n == Connector.OPEN:
                    minimised_news_connectors.append(Connector.OPEN)
                else:
                    minimised_news_connectors.append(Connector.CONNECTION)
            case Direction.W:
                if n in [Connector.VERTICAL, Connector.I7, Connector.J,
                         Connector.BLOCKAGE]:
                    minimised_news_connectors.append(Connector.BLOCKAGE)
                elif n == Connector.OPEN:
                    minimised_news_connectors.append(Connector.OPEN)
                else:
                    minimised_news_connectors.append(Connector.CONNECTION)
            case Direction.S:
                if n in [Connector.HORIZONTAL, Connector.F, Connector.I7,
                         Connector.BLOCKAGE]:
                    minimised_news_connectors.append(Connector.BLOCKAGE)
                elif n == Connector.OPEN:
                    minimised_news_connectors.append(Connector.OPEN)
                else:
                    minimised_news_connectors.append(Connector.CONNECTION)
    return minimised_news_connectors


def visualise_board(board: dict[Point, Connector]) -> str:
    min_x = min(p.x for p in board.keys())
    max_x = max(p.x for p in board.keys())
    min_y = min(p.y for p in board.keys())
    max_y = max(p.y for p in board.keys())
    lines = []
    for j in range(min_y, max_y + 1):
        line = ''
        for i in range(min_x, max_x + 1):
            p = Point(i, j)
            connector = board.get(p, 999)
            match connector:
                case Connector.BLOCKAGE:
                    line += '#'
                case Connector.OPEN:
                    line += '.'
                case Connector.HORIZONTAL:
                    line += '-'
                case Connector.VERTICAL:
                    line += '|'
                case Connector.F:
                    line += 'F'
                case Connector.L:
                    line += 'L'
                case Connector.J:
                    line += 'J'
                case Connector.I7:
                    line += '7'
                case Connector.I:
                    line += 'I'
                case Connector.E:
                    line += 'E'
                case Connector.I3:
                    line += '3'
                case Connector.X:
                    line += '+'
                case Connector.T:
                    line += 'T'
                case 999:
                    line += '?'
                case _:
                    raise ValueError(f'Unknown character: {p.id}')
        lines.append(line)
    field = '\n'.join(lines)
    img = pbc.string_to_image(field, value_colors={'*': (255, 255, 255),
                                                   '#': (0, 0, 0),
                                                   '-': AOC_BLUE_RGB,
                                                   '|': AOC_BLUE_RGB,
                                                   '7': AOC_BLUE_RGB,
                                                   'F': AOC_BLUE_RGB,
                                                   'L': AOC_BLUE_RGB,
                                                   'J': AOC_BLUE_RGB},
                              render_style=pbc.RenderStyle.COLORED_CELLS_WITH_BACKGROUND_TEXT,
                              background_color='gray')
    pbc.save_image(img, './dataviz/day09_part1_board.png')
    return field


def part1(input_: InputType) -> int:
    data = parse_file(input_)
    return board_cost(repair_board(data))


def identify_open_clusters(board: dict[Point, Connector]) -> list[set[Point]]:
    open_points = {p for p, c in board.items() if c == Connector.OPEN}
    clusters = []
    while open_points:
        cluster = set()
        to_visit = {open_points.pop()}
        while to_visit:
            p = to_visit.pop()
            cluster.add(p)
            for n in p.immediate_neighbors:
                if n in open_points:
                    to_visit.add(n)
                    open_points.remove(n)
        clusters.append(cluster)
    return clusters


def identify_connections_into_clusters(board: dict[Point, Connector], clusters: list[set[Point]]) -> dict[int, set[Point]]:
    cluster_connections = {}
    board_points = set(board.keys())
    for cluster_id, cluster in enumerate(clusters):
        connections = []
        for p in cluster:
            ns = get_minimised_news_neighbors(board, p, board_points)
            for n in ns:
                if n == Connector.CONNECTION:
                    connections.append(n)
        cluster_connections[cluster_id] = connections
    return cluster_connections


def repair_board(data: list[str]) -> dict[Point, Connector]:
    board = build_board(data)
    new_board = infer_board_connectors(board)
    while new_board != board:
        board = new_board
        new_board = infer_board_connectors(board)
    return new_board


def populate_possible_connectors(board: dict[Point, Connector]) -> dict[Point, set[Connector]]:
    possible_connectors = {}
    points = set(board.keys())
    for p, connector in board.items():
        if connector != Connector.OPEN:
            continue
        minimised_news_connectors = get_minimised_news_neighbors(board, p, points)
        possible_connectors[p] = set()
        match minimised_news_connectors:
            case [Connector.BLOCKAGE, Connector.OPEN, Connector.OPEN, Connector.CONNECTION]:
                possible_connectors[p].extend([Connector.F, Connector.I7])
            case [Connector.BLOCKAGE, Connector.OPEN, Connector.CONNECTION, Connector.OPEN]:
                possible_connectors[p].extend([Connector.HORIZONTAL, Connector.I7])
            case [Connector.BLOCKAGE, Connector.CONNECTION, Connector.OPEN, Connector.OPEN]:
                possible_connectors[p].extend([Connector.HORIZONTAL, Connector.F])
            # When the block is N/E/W/S there can be 2 connections, so we can
            # have 2 possible connectors and 3 orientations. For example, if
            # the block is N/E/W/S, we can have a L or J connector, and we can
            # rotate it 3 times to get the other orientations.
            # need to do this for the rest

            case [Connector.OPEN, Connector.BLOCKAGE, Connector.OPEN, Connector.CONNECTION]:
                possible_connectors[p].extend([Connector.VERTICAL, Connector.I7])
            case [Connector.CONNECTION, Connector.OPEN, Connector.OPEN, Connector.CONNECTION]:
                possible_connectors[p].extend([Connector.L, Connector.J])
    return possible_connectors


def part2(input_: InputType) -> int:
    data = parse_file(input_)
    board = repair_board(data)
    clusters = identify_open_clusters(board)
    print(f'Identified {len(clusters)} open clusters.')
    #cluster_connections = identify_connections_into_clusters(board, clusters)
    #for cluster_id, connections in cluster_connections.items():
    #    print(f'Cluster {cluster_id} has {len(connections)} connections: {connections}')
    #new_board = populate_additional_connectors(board)
    #print(visualise_board(board))
    return 0


if __name__ == "__main__":
    #print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.EXAMPLE2)}')
