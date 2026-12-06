from dataclasses import dataclass
from aoc import InputType, parse_file, visualise_network, Point
import networkx as nx
import matplotlib.pyplot as plt


def connections_in_row(row: str, connections: dict[int, set[int]]) -> dict[int, set[int]]:
    start, ends = row.split('-')
    start = int(start)
    ends = {int(e) for e in ends.split(',')}
    for end in ends:
        if start not in connections:
            connections[start] = set()
        if end not in connections:
            connections[end] = set()
        connections[start].add(end)
        connections[end].add(start)
    return connections


def part1(input_: InputType) -> int:
    data = parse_file(input_)
    connections = {}
    graph = nx.Graph()
    for row in data:
        connections = connections_in_row(row, connections)
    graph.add_edges_from((k, v) for k, vs in connections.items() for v in vs)
    return nx.center(graph)[0]


def part2(input_: InputType) -> tuple[int, int]:
    data = parse_file(input_)
    connections = {}
    graph = nx.Graph()
    for row in data:
        connections = connections_in_row(row, connections)
    graph.add_edges_from((k, v) for k, vs in connections.items() for v in vs)
    point1 = Point(47, 30, id=1)
    point2 = Point(29, 59, id=2)
    point3 = Point(56, 35, id=3)

    corners = set()
    for k, neighbors in connections.items():
        if len(neighbors) == 2:
            corners.add(k)
    origin = corners.pop()

    adjacents = {c for c in corners if len(nx.shortest_path(graph, source=origin, target=c))-1 != 80}
    corner2 = adjacents.pop()
    temp_points = []
    for p in [point1, point2, point3]:
        dA = len(nx.shortest_path(graph, source=origin, target=p.id))-1
        dB = len(nx.shortest_path(graph, source=corner2, target=p.id))-1
        x = (dA - dB)//2 + 20
        y = dA - x
        temp_points.append((x, y))
    tp1 = temp_points[0]
    tp2 = temp_points[1]

    mx = (point1.x - point2.x)/(tp1[0] - tp2[0])
    kx = point1.x - mx * tp1[0]

    my = (point1.y - point2.y)/(tp1[1] - tp2[1])
    ky = point1.y - my * tp1[1]

    dA = len(nx.shortest_path(graph, source=origin, target=2026))-1
    dB = len(nx.shortest_path(graph, source=corner2, target=2026))-1

    x = (dA - dB)//2 + 20
    y = dA - x

    yy = my*y + ky
    xx = mx*x + kx
    return int(xx), int(yy)


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
