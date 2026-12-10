import heapq

from aoc import InputType, parse_file, Point, Direction, timer, profile, print_profile, \
    TimeUnit
from enum import StrEnum
import math
from collections import deque
from itertools import count

class Tile(StrEnum):
    PATH = '.'
    WALL = '#'
    ROBOT = '@'
    SHELTER = 'S'


def find_connected_path(full_map: dict[Point, Tile], start: Point) -> dict[Point, Tile]:
    connected_paths = {}
    to_visit = [start]
    while to_visit:
        current = to_visit.pop()
        if current in connected_paths:
            continue
        connected_paths[current] = full_map[current]
        for neighbor in current.immediate_neighbors:
            if neighbor in full_map and full_map[neighbor] in (Tile.PATH, Tile.ROBOT, Tile.SHELTER):
                to_visit.append(neighbor)
    return connected_paths


def find_robot_regions(full_map: dict[Point, Tile]) -> dict[int, list[dict[Point, Tile]]]:
    robots = [point for point, tile in full_map.items() if tile == Tile.ROBOT]
    robot_groups = {r.y: [] for r in robots}
    robot_regions = []
    for robot in robots:
        region = find_connected_path(full_map, robot)
        robot_regions.append(region)
        robot_groups[robot.y].append(region)
    return robot_groups


def find_shortest_path_point_to_point(maze: dict[Point, Tile], start: Point, end: Point) -> int:
    distances = {start: 0}
    to_visit = [start]
    while to_visit:
        current = to_visit.pop(0)
        if current == end:
            break
        for neighbor in current.immediate_neighbors:
            if neighbor in maze and maze[neighbor] in (Tile.PATH, Tile.ROBOT, Tile.SHELTER) and neighbor not in distances:
                distances[neighbor] = distances[current] + 1
                to_visit.append(neighbor)
    return distances[end] if end in distances else -1


def direction_neighbour_sets(point_set: frozenset[Point], valid_points: frozenset[Point]) -> list[frozenset[Point]]:
    north_neighbor_set = set()
    east_neighbor_set = set()
    west_neighbor_set = set()
    south_neighbor_set = set()
    for point in point_set:
        new_north = point.point_in_direction(Direction.N)
        new_east = point.point_in_direction(Direction.E)
        new_west = point.point_in_direction(Direction.W)
        new_south = point.point_in_direction(Direction.S)
        north_neighbor_set.add(new_north if new_north in valid_points else point)
        east_neighbor_set.add(new_east if new_east in valid_points else point)
        west_neighbor_set.add(new_west if new_west in valid_points else point)
        south_neighbor_set.add(new_south if new_south in valid_points else point)
    return [frozenset(north_neighbor_set), frozenset(east_neighbor_set), frozenset(west_neighbor_set), frozenset(south_neighbor_set)]


def steps_for_robots_to_shelters(mazes: list[dict[Point, Tile]]) -> int:
    robots, shelters, valid_points = get_mazes(mazes)
    distances = {robots: 0}
    to_visit = deque([robots])
    while to_visit:
        current = to_visit.popleft()
        if current == shelters:
            break
        check_neighbors(current, distances, to_visit, valid_points)
    return distances[shelters] if shelters in distances else -1


def get_mazes(mazes: list[dict[Point, Tile]]) -> tuple[
    frozenset[Point], frozenset[Point], frozenset[Point]]:
    robots = frozenset(
        [point for maze in mazes for point, tile in maze.items() if
         tile == Tile.ROBOT])
    shelters = frozenset(
        [point for maze in mazes for point, tile in maze.items() if
         tile == Tile.SHELTER])
    valid_points = frozenset(
        [point for maze in mazes for point, tile in maze.items() if
         tile in (Tile.PATH, Tile.ROBOT, Tile.SHELTER)])
    return robots, shelters, valid_points


def check_neighbors(current: frozenset[Point],
                    distances: dict[frozenset[Point], int],
                    to_visit: deque[frozenset[Point]],
                    valid_points: frozenset[Point]):
    for neighbor_set in direction_neighbour_sets(current, valid_points):
        if neighbor_set not in distances:
            distances[neighbor_set] = distances[current] + 1
            to_visit.append(neighbor_set)


def find_shortest_steps_for_robot_to_shelter(maze: dict[Point, Tile]) -> int:
    robot = [point for point, tile in maze.items() if tile == Tile.ROBOT][0]
    shelter = [point for point, tile in maze.items() if tile == Tile.SHELTER][0]
    return find_shortest_path_point_to_point(maze, robot, shelter)


@timer()
def part1(input_: InputType) -> int:
    robot_regions, full_map = parse_data(input_)
    distances = []
    for key, mazes in robot_regions.items():
        region_steps = [find_shortest_steps_for_robot_to_shelter(maze) for maze in mazes]
        distances.append(sum(region_steps))
    return math.prod(distances)


def parse_data(input_: InputType) -> tuple[dict[int, list[dict[Point, Tile]]], dict[Point, Tile]]:
    data = parse_file(input_)
    full_map = {}
    for j, line in enumerate(data):
        for i, char in enumerate(line):
            match char:
                case '#':
                    full_map[Point(i, j)] = Tile.WALL
                case '.':
                    full_map[Point(i, j)] = Tile.PATH
                case '@':
                    full_map[Point(i, j)] = Tile.ROBOT
                case 'S':
                    full_map[Point(i, j)] = Tile.SHELTER
                case _:
                    pass
    robot_regions = find_robot_regions(full_map)
    return robot_regions, full_map


def find_all_neighbours(full_map: dict[Point, Tile]) -> dict[Point, list[Point]]:
    valid_tiles = (Tile.PATH, Tile.ROBOT, Tile.SHELTER)
    neighbors = {}
    for p, tile in full_map.items():
        if tile not in valid_tiles:
            continue
        neighbors[p] = [p1 if full_map[p1] in valid_tiles else p for p1 in p.immediate_neighbors]
    return neighbors

def bfs2(start, end, step):
    distances = {start: 0}
    to_visit = deque([start])
    while to_visit:
        current = to_visit.popleft()
        if current == end:
            break
        for nxt in neighbours(current, step):
            if nxt not in distances:
                distances[nxt] = distances[current] + 1
                to_visit.append(nxt)

    return distances[end] if end in distances else -1


def distances_to_shelters(shelters, step, valid_points):
    dist = [999999] * len(valid_points)
    queue = deque(shelters)
    for s in shelters:
        dist[s] = 0
    while queue:
        current = queue.popleft()
        for table in step:
            nxt = table[current]
            if dist[nxt] == 999999:
                dist[nxt] = dist[current] + 1
                queue.append(nxt)
    return dist


def h(state, dist):
    return max(dist[i] for i in state)


def astar(start, end, step, valid_points):
    dist = distances_to_shelters(end, step, valid_points)
    tiebreak = count()
    best = {start: 0}
    heap = [(h(start, dist), next(tiebreak), 0, start)]
    while heap:
        f, _, g, current = heapq.heappop(heap)
        if current == end:
            return g
        if g > best[current]:
            continue
        for nxt in neighbours(current, step):
            new_g = g + 1
            if new_g < best.get(nxt, 999999):
                best[nxt] = new_g
                heapq.heappush(heap, (new_g + h(nxt, dist), next(tiebreak), new_g, nxt))
    return -1


@timer()
def part2_but_fast(input_: InputType) -> int:
    robot_regions, full_map = parse_data(input_)
    valid_points = frozenset(
        [point for point, tile in full_map.items() if
         tile in (Tile.PATH, Tile.ROBOT, Tile.SHELTER)])
    cell_ids = {point: idx for idx, point in enumerate(valid_points)}
    step = []
    for d in Direction:
        table = []
        for p in cell_ids:
            q = p.point_in_direction(d)
            table.append(cell_ids[q] if q in cell_ids else cell_ids[p])
        step.append(table)

    distances = []
    for key, mazes in robot_regions.items():
        robot_points = [p for maze in mazes for p in maze if full_map[p] == Tile.ROBOT]
        shelter_points = [p for maze in mazes for p in maze if full_map[p] == Tile.SHELTER]
        robots   = frozenset(cell_ids[p] for p in robot_points)
        shelters = frozenset(cell_ids[p] for p in shelter_points)
        region_steps = astar(robots, shelters, step, valid_points)
        distances.append(region_steps)

    return math.prod(distances)


def neighbours(state, step):
    for table in step:
        yield frozenset(table[i] for i in state)


def part2(input_: InputType) -> int:
    robot_regions, full_map = parse_data(input_)
    distances = []
    for key, mazes in robot_regions.items():
        region_steps = steps_for_robots_to_shelters(mazes)
        print(region_steps)
        distances.append(region_steps)
    return math.prod(distances)


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2_but_fast(InputType.INPUT)}')
