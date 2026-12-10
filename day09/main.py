from typing import Any

from aoc import InputType, parse_file, Point, Direction, AOC_BLUE_RGB, timer, TimeUnit, profile, \
    print_profile
from enum import IntEnum
import paintbychar as pbc


class C(IntEnum):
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


def build_board(data: list[str]) -> dict[Point, C]:
    board = {}
    for j, line in enumerate(data):
        for i, char in enumerate(line):
            p = Point(i, j)
            match char:
                case '#':
                    board[p] = C.BLOCKAGE
                case '.':
                    board[p] = C.OPEN
                case '-':
                    board[p] = C.HORIZONTAL
                case '|':
                    board[p] = C.VERTICAL
                case 'F':
                    board[p] = C.F
                case 'L':
                    board[p] = C.L
                case 'J':
                    board[p] = C.J
                case '7':
                    board[p] = C.I7
                case _:
                    raise ValueError(f'Unknown character: {char}')
    return board


def board_cost(board: dict[Point, C]) -> int:
    cost = 0
    for p, connector in board.items():
        match connector:
            case C.BLOCKAGE:
                base = 0
            case C.OPEN:
                base = 0
            case C.HORIZONTAL:
                base = 3
            case C.VERTICAL:
                base = 2
            case C.F:
                base = 5
            case C.L:
                base = 11
            case C.J:
                base = 13
            case C.I7:
                base = 7
            case _:
                raise ValueError(f'Unknown character: {p.id}')
        cost += base * (1 + p.x*1000 + p.y)
    return cost


def infer_board_connectors(board: dict[Point, C]) -> dict[Point, C]:
    new_board = {}
    points = set(board.keys())
    for p, connector in board.items():
        if connector != C.OPEN:
            new_board[p] = connector
            continue
        elif connector == C.OPEN:
            # Check neighbors
            minimised_news_connectors = get_minimised_news_neighbors(board,p, points)

            match minimised_news_connectors:
                # N - E - W - S
                case [C.BLOCKAGE, C.CONNECTION, C.CONNECTION, C.BLOCKAGE] \
                     | [C.OPEN, C.CONNECTION, C.CONNECTION, C.OPEN] \
                     | [C.OPEN, C.CONNECTION, C.CONNECTION, C.BLOCKAGE] \
                     | [C.BLOCKAGE, C.CONNECTION, C.CONNECTION, C.OPEN] \
                     | [C.BLOCKAGE, C.OPEN, C.CONNECTION, C.BLOCKAGE] \
                     | [C.BLOCKAGE, C.CONNECTION, C.OPEN, C.BLOCKAGE] \
                     | [C.BLOCKAGE, C.OPEN, C.OPEN, C.BLOCKAGE] :
                    new_board[p] = C.HORIZONTAL
                    continue
                case [C.CONNECTION, C.BLOCKAGE, C.BLOCKAGE, C.CONNECTION] \
                     | [C.CONNECTION, C.OPEN, C.OPEN, C.CONNECTION] \
                     | [C.CONNECTION, C.BLOCKAGE, C.OPEN, C.CONNECTION] \
                     | [C.CONNECTION, C.OPEN, C.BLOCKAGE, C.CONNECTION] \
                     | [C.OPEN, C.BLOCKAGE, C.BLOCKAGE, C.OPEN] \
                     | [C.CONNECTION, C.BLOCKAGE, C.BLOCKAGE, C.OPEN]\
                     | [C.OPEN, C.BLOCKAGE, C.BLOCKAGE, C.CONNECTION]:
                    new_board[p] = C.VERTICAL
                    continue
                case [C.CONNECTION, C.CONNECTION, C.BLOCKAGE, C.BLOCKAGE] \
                     | [C.CONNECTION, C.CONNECTION, C.OPEN, C.OPEN] \
                     | [C.CONNECTION, C.CONNECTION, C.OPEN, C.BLOCKAGE] \
                     | [C.CONNECTION, C.CONNECTION, C.BLOCKAGE, C.OPEN]\
                     | [C.OPEN, C.CONNECTION, C.BLOCKAGE, C.BLOCKAGE] \
                     | [C.CONNECTION, C.OPEN, C.BLOCKAGE, C.BLOCKAGE] \
                     | [C.OPEN, C.OPEN, C.BLOCKAGE, C.BLOCKAGE]:
                    new_board[p] = C.L
                    continue
                case [C.CONNECTION, C.BLOCKAGE, C.CONNECTION, C.BLOCKAGE] \
                     | [C.CONNECTION, C.OPEN, C.CONNECTION, C.OPEN] \
                     | [C.CONNECTION, C.BLOCKAGE, C.CONNECTION, C.OPEN] \
                     | [C.CONNECTION, C.OPEN, C.CONNECTION, C.BLOCKAGE] \
                     | [C.CONNECTION, C.BLOCKAGE, C.OPEN, C.BLOCKAGE]\
                     | [C.OPEN, C.BLOCKAGE, C.CONNECTION, C.BLOCKAGE]\
                     | [C.OPEN, C.BLOCKAGE, C.OPEN, C.BLOCKAGE]:
                    new_board[p] = C.J
                    continue
                case [C.BLOCKAGE, C.CONNECTION, C.BLOCKAGE, C.CONNECTION] \
                     | [C.OPEN, C.CONNECTION, C.OPEN, C.CONNECTION] \
                     | [C.BLOCKAGE, C.CONNECTION, C.OPEN, C.CONNECTION] \
                     | [C.OPEN, C.CONNECTION, C.BLOCKAGE, C.CONNECTION] \
                     | [C.BLOCKAGE, C.OPEN, C.BLOCKAGE, C.CONNECTION] \
                     | [C.BLOCKAGE, C.CONNECTION, C.BLOCKAGE, C.OPEN] \
                     | [C.BLOCKAGE, C.OPEN, C.BLOCKAGE, C.OPEN]:
                    new_board[p] = C.F
                    continue
                case [C.BLOCKAGE, C.BLOCKAGE, C.CONNECTION, C.CONNECTION] \
                     | [C.OPEN, C.OPEN, C.CONNECTION, C.CONNECTION] \
                     | [C.BLOCKAGE, C.OPEN, C.CONNECTION, C.CONNECTION] \
                     | [C.OPEN, C.BLOCKAGE, C.CONNECTION, C.CONNECTION] \
                     | [C.BLOCKAGE, C.BLOCKAGE, C.OPEN, C.CONNECTION] \
                     | [C.BLOCKAGE, C.BLOCKAGE, C.CONNECTION, C.OPEN] \
                     | [C.BLOCKAGE, C.BLOCKAGE, C.OPEN, C.OPEN]:
                    new_board[p] = C.I7
                    continue
                case _:
                    new_board[p] = C.OPEN
                    continue
    return new_board


def get_minimised_news_neighbors(board: dict[Point, C], p: Point, points) -> list[
    Any]:
    news_neighbors = p.points_in_directions(
        [Direction.N, Direction.E, Direction.W, Direction.S])
    news_connectors = [board[n] if n in points else C.BLOCKAGE
                       for n in news_neighbors]

    minimised_news_connectors = []
    for d, n in zip([Direction.N, Direction.E, Direction.W, Direction.S],
                    news_connectors):
        match d:
            case Direction.N:
                if n in [C.HORIZONTAL, C.J, C.L,
                         C.BLOCKAGE]:
                    minimised_news_connectors.append(C.BLOCKAGE)
                elif n == C.OPEN:
                    minimised_news_connectors.append(C.OPEN)
                else:
                    minimised_news_connectors.append(C.CONNECTION)
            case Direction.E:
                if n in [C.VERTICAL, C.F, C.L,
                         C.BLOCKAGE]:
                    minimised_news_connectors.append(C.BLOCKAGE)
                elif n == C.OPEN:
                    minimised_news_connectors.append(C.OPEN)
                else:
                    minimised_news_connectors.append(C.CONNECTION)
            case Direction.W:
                if n in [C.VERTICAL, C.I7, C.J,
                         C.BLOCKAGE]:
                    minimised_news_connectors.append(C.BLOCKAGE)
                elif n == C.OPEN:
                    minimised_news_connectors.append(C.OPEN)
                else:
                    minimised_news_connectors.append(C.CONNECTION)
            case Direction.S:
                if n in [C.HORIZONTAL, C.F, C.I7,
                         C.BLOCKAGE]:
                    minimised_news_connectors.append(C.BLOCKAGE)
                elif n == C.OPEN:
                    minimised_news_connectors.append(C.OPEN)
                else:
                    minimised_news_connectors.append(C.CONNECTION)
    return minimised_news_connectors


def visualise_board(board: dict[Point, C]) -> str:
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
                case C.BLOCKAGE:
                    line += '#'
                case C.OPEN:
                    line += '.'
                case C.HORIZONTAL:
                    line += '-'
                case C.VERTICAL:
                    line += '|'
                case C.F:
                    line += 'F'
                case C.L:
                    line += 'L'
                case C.J:
                    line += 'J'
                case C.I7:
                    line += '7'
                case C.I:
                    line += 'I'
                case C.E:
                    line += 'E'
                case C.I3:
                    line += '3'
                case C.X:
                    line += '+'
                case C.T:
                    line += 'T'
                case 999:
                    line += '?'
                case _:
                    raise ValueError(f'Unknown character: {p.id}')
        lines.append(line)
    field = '\n'.join(lines)
    #img = pbc.string_to_image(field, value_colors={'*': (255, 255, 255),
    #                                               '#': (0, 0, 0),
    #                                               '-': AOC_BLUE_RGB,
    #                                               '|': AOC_BLUE_RGB,
    #                                               '7': AOC_BLUE_RGB,
    #                                               'F': AOC_BLUE_RGB,
    #                                               'L': AOC_BLUE_RGB,
    #                                               'J': AOC_BLUE_RGB},
    #                          
    #                          
    # render_style=pbc.RenderStyle.COLORED_CELLS_WITH_BACKGROUND_TEXT,
    #                          background_color='gray')
    # pbc.save_image(img, './dataviz/day09_part1_board.png')
    return field


@profile
def part1(input_: InputType) -> int:
    data = parse_file(input_)
    return board_cost(repair_board(data))


def identify_open_clusters(board: dict[Point, C]) -> list[set[Point]]:
    open_points = {p for p, c in board.items() if c == C.OPEN}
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


def identify_connections_into_clusters(
    board: dict[Point, C],
    clusters: list[set[Point]],
) -> dict[int, set[tuple[Point, Direction]]]:
    directions = [Direction.N, Direction.E, Direction.W, Direction.S]
    opposite = {
        Direction.N: Direction.S,
        Direction.E: Direction.W,
        Direction.W: Direction.E,
        Direction.S: Direction.N,
    }
    connections = {}

    for cluster_id, cluster in enumerate(clusters):
        ports = set()
        for p in cluster:
            for direction in directions:
                neighbor = p.point_in_direction(direction)
                if neighbor in cluster:
                    continue

                connector = board.get(neighbor, C.BLOCKAGE)
                if connector in (C.OPEN, C.BLOCKAGE):
                    continue
                if opposite[direction] in get_connection_directions(connector):
                    ports.add((p, direction))

        connections[cluster_id] = ports

    return connections


def identify_cluster_boundary_links(
    board: dict[Point, C],
    cluster: set[Point],
    ports: set[tuple[Point, Direction]],
) -> tuple[frozenset[tuple[Point, Direction]], ...]:
    """Return the boundary ports connected through each cluster component."""
    opposite = {
        Direction.N: Direction.S,
        Direction.E: Direction.W,
        Direction.W: Direction.E,
        Direction.S: Direction.N,
    }
    unvisited = set(cluster)
    links = []

    while unvisited:
        start = unvisited.pop()
        component = {start}
        to_visit = [start]
        component_ports = set()

        while to_visit:
            p = to_visit.pop()
            connector = board[p]
            connector_directions = get_connection_directions(connector)

            for port_point, direction in ports:
                if port_point == p and direction in connector_directions:
                    component_ports.add((port_point, direction))

            for direction in connector_directions:
                neighbor = p.point_in_direction(direction)
                if neighbor not in unvisited or neighbor not in cluster:
                    continue
                neighbor_directions = get_connection_directions(board[neighbor])
                if opposite[direction] in neighbor_directions:
                    unvisited.remove(neighbor)
                    component.add(neighbor)
                    to_visit.append(neighbor)

        links.append(frozenset(component_ports))

    return tuple(sorted(
        links,
        key=lambda group: tuple(sorted(
            (point.x, point.y, direction.value)
            for point, direction in group
        )),
    ))


def repair_board(data: list[str]) -> dict[Point, C]:
    board = build_board(data)
    new_board = infer_board_connectors(board)
    while new_board != board:
        board = new_board
        new_board = infer_board_connectors(board)
    return new_board


def populate_possible_connectors(board: dict[Point, C]) -> dict[Point, set[C]]:
    possible_connectors: dict[Point, set[C]] = {}
    points = set(board.keys())
    for p, connector in board.items():
        if connector != C.OPEN:
            continue
        neighbors = get_minimised_news_neighbors(board, p, points)
        possible_connectors[p] = {
            candidate
            for candidate in (
                C.HORIZONTAL, C.VERTICAL, C.F, C.L, C.J, C.I7
            )
            if all(
                (neighbor != C.CONNECTION
                 or direction in get_connection_directions(candidate))
                and (neighbor != C.BLOCKAGE
                     or direction not in get_connection_directions(candidate))
                for direction, neighbor in zip(
                    [Direction.N, Direction.E, Direction.W, Direction.S],
                    neighbors,
                )
            )
        }
    return possible_connectors


def get_connection_directions(connector: C) -> list[Direction]:
    match connector:
        case C.HORIZONTAL:
            return [Direction.E, Direction.W]
        case C.VERTICAL:
            return [Direction.N, Direction.S]
        case C.F:
            return [Direction.S, Direction.E]
        case C.L:
            return [Direction.N, Direction.E]
        case C.J:
            return [Direction.N, Direction.W]
        case C.I7:
            return [Direction.S, Direction.W]
        case _:
            raise ValueError(f'Unknown connector: {connector}')


def count_continuous_pipes(board: dict[Point, C]) -> list[set[Point]]:
    unvisited = {p for p, c in board.items() if c not in [C.OPEN,
                                                          C.BLOCKAGE]}
    continuous_pipes = []
    while unvisited:
        start = unvisited.pop()
        pipe = {start}
        stack = [start]

        while stack:
            p = stack.pop()
            neighbors = p.points_in_directions(
                get_connection_directions(board[p])
            )
            for neighbor in neighbors:
                if neighbor in unvisited:
                    unvisited.remove(neighbor)
                    pipe.add(neighbor)
                    stack.append(neighbor)
        continuous_pipes.append(pipe)
    return continuous_pipes


def search(board: dict[Point, C], trail: list[tuple[Point, C]]) -> dict[Point, C] | None:
    while True:
        options = populate_possible_connectors(board)
        if any(not choices for choices in options.values()):
            return None
        if not options:
            return board if len(count_continuous_pipes(board)) == 1 else None

        forced = {p: next(iter(choices)) for p, choices in options.items() if len(choices) == 1}
        if not forced:
            break
        for p, v in forced.items():
            assign(board, trail, p, v)

    p = min(options, key=lambda point: len(options[point]))
    for connector in options[p]:
        mark = len(trail)              # checkpoint
        assign(board, trail, p, connector)
        result = search(board, trail)
        if result is not None:
            return result
        undo(board, trail, mark)       # full rollback of this branch
    return None


@profile
def assign(board: dict[Point, C], trail: list[tuple[Point, C]], p: Point, value: C) -> None:
    if board[p] == value:
        return
    trail.append((p, board[p]))   # log old value once per write
    board[p] = value


@profile
def undo(board: dict[Point, C], trail: list[tuple[Point, C]], mark: int) -> None:
    while len(trail) > mark:
        p, old = trail.pop()
        board[p] = old


def deduce_board(board: dict[Point, C]) -> dict[Point, C] | None:
    board = board.copy()
    while True:
        options = populate_possible_connectors(board)
        if any(not choices for choices in options.values()):
            return None

        forced = {
            p: next(iter(choices))
            for p, choices in options.items()
            if len(choices) == 1
        }
        if not forced:
            return board

        board.update(forced)


@profile
def part2(input_: InputType) -> int:
    data = parse_file(input_)
    board = repair_board(data)
    #pipes = count_continuous_pipes(board)
    #print(visualise_board(board))
    #connections = identify_connections_into_clusters(board, identify_open_clusters(board))
    #for c in connections:
    #    print(f'Cluster {c} has {len(connections[c])} connections: {connections[c]}')
    #possible_connectors = populate_possible_connectors(board)
    trail = []
    new = search(board, trail)
    if new is None:
        print('No solution found.')

    #clusters = identify_open_clusters(board)
    #print(f'Identified {len(clusters)} open clusters.')
    #cluster_connections = identify_connections_into_clusters(board, clusters)
    #for cluster_id, connections in cluster_connections.items():
    #    print(f'Cluster {cluster_id} has {len(connections)} connections: {connections}')
    #new_board = populate_additional_connectors(board)
    #print(visualise_board(board))
    return board_cost(new)


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
    print_profile()
