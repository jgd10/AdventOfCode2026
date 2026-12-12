from dataclasses import dataclass
from aoc import InputType, parse_file, Point, Direction
from collections import deque
from enum import Enum
import heapq
from itertools import count


COMPASS = [Direction.N, Direction.E, Direction.W, Direction.S]


@dataclass(frozen=True)
class Node:
    points: frozenset[Point]
    boundary: Direction | None = None
    
    def get_neighbors(self):
        neighbors = []
        for p in self.points:
            neighbors.extend([Node(frozenset([p, n])) for n in 
                              p.immediate_neighbors if n not in self.points])
        return neighbors
    

class DPair(Enum):
    NS = 1
    EW = 2
    NE = 3
    NW = 4
    SE = 5
    SW = 6
    

PAIRS = {DPair.NS: frozenset([Direction.N, Direction.S]),
         DPair.EW: frozenset([Direction.E, Direction.W]),
         DPair.NE: frozenset([Direction.N, Direction.E]),
         DPair.NW: frozenset([Direction.N, Direction.W]),
         DPair.SE: frozenset([Direction.S, Direction.E]),
         DPair.SW: frozenset([Direction.S, Direction.W])}


@dataclass
class DSteps:
    north_south: int | None
    east_west: int | None
    north_east: int | None
    north_west: int | None
    south_east: int | None
    south_west: int | None
    
    @property
    def all(self):
        return (self.north_south, self.east_west, self.north_east, 
                self.north_west, self.south_east, self.south_west)
    
    def steps_from(self, direction: Direction):
        match direction:
            case Direction.N:
                return self.north_south, self.north_west, self.north_east
            case Direction.E:
                return self.east_west, self.north_east, self.south_east
            case Direction.W:
                return self.east_west, self.north_west, self.south_west
            case Direction.S:
                return self.north_south, self.south_east, self.south_west


@dataclass
class Network:
    nodes: set[Node]
    workshops: dict[str, Workshop]
    points: dict[Point, str]
    
    @classmethod
    def from_workshops(cls, ws: dict[str, Workshop]):
        nodes = ws['T'].nodes
        points = ws['T'].map_r
        return cls(nodes, ws, points)
        
    def distance_between_nodes(self, node1: Node, node2: Node) -> int | None:
        if len(node1.points) == len(node2.points) == 1:
            if node1 == node2:
                return 0
            shared_point = next(iter(node1.points))
            if shared_point not in node2.points:
                raise ValueError(f"Nodes {node1} and {node2} do not share a point")
            if node1.boundary is None or node2.boundary is None:
                raise ValueError("Boundary nodes must have a boundary direction")
            workshop = self.workshops[self.points[shared_point]]
            return workshop.shortest_paths.get(
                frozenset((node1.boundary, node2.boundary))
            )

        if len(node1.points) == 1 or len(node2.points) == 1:
            boundary_node, edge_node = (
                (node1, node2) if len(node1.points) == 1 else (node2, node1)
            )
            if len(edge_node.points) != 2:
                raise ValueError(f"Unsupported node sizes: {node1}, {node2}")

            shared_point = next(iter(boundary_node.points))
            if shared_point not in edge_node.points:
                raise ValueError(f"Nodes {node1} and {node2} do not share a point")
            if boundary_node.boundary is None:
                raise ValueError("Boundary node must have a boundary direction")

            adjacent_point = next(p for p in edge_node.points if p != shared_point)
            edge_direction = shared_point.direction_of(adjacent_point)
            workshop = self.workshops[self.points[shared_point]]
            return workshop.shortest_paths.get(
                frozenset((edge_direction, boundary_node.boundary))
            )

        if len(node1.points) != 2 or len(node2.points) != 2:
            raise ValueError(f"Unsupported node sizes: {node1}, {node2}")

        shared_points = node1.points & node2.points
        if len(shared_points) != 1:
            raise ValueError(f"Nodes {node1} and {node2} must share exactly one point")
        shared_point = next(iter(shared_points))
        adjacent1 = next(p for p in node1.points if p != shared_point)
        adjacent2 = next(p for p in node2.points if p != shared_point)
        directions = frozenset((
            shared_point.direction_of(adjacent1),
            shared_point.direction_of(adjacent2),
        ))
        workshop = self.workshops[self.points[shared_point]]
        return workshop.shortest_paths[directions]

    def neighbours_of(self, other: Node) -> dict[Node, int]:
        ns = other.get_neighbors()
        neighbors = [n for n in other.get_neighbors() if n in self.nodes]
        if len(neighbors) < 6:
            for n in ns:
                p1, p2 = n.points
                if p1 in self.points and p2 not in self.points:
                    neighbors.append(Node(frozenset([p1]), p1.direction_of(
                        p2)))
                if p1 not in self.points and p2 in self.points:
                    neighbors.append(Node(frozenset([p2]), p2.direction_of(
                        p1))) 
                    
        return {nn: self.distance_between_nodes(other, nn) for nn in neighbors}
    

def bfs2(start: Node, ends: set[Node], network: Network) -> int | float:
    distances = {start: 0}
    tie_breaker = count()
    to_visit = [(0, next(tie_breaker), start)]
    while to_visit:
        distance, _, current = heapq.heappop(to_visit)
        # Ignore an outdated heap entry if a shorter route was found later.
        if distance != distances[current]:
            continue
        # The first target removed from the heap has the minimum distance.
        if current in ends:
            return distance
        for neighbor, edge_cost in network.neighbours_of(current).items():
            if edge_cost is None:
                continue
            new_distance = distance + edge_cost
            if new_distance < distances.get(neighbor, float("inf")):
                distances[neighbor] = new_distance
                heapq.heappush(
                    to_visit,
                    (new_distance, next(tie_breaker), neighbor),
                )
    return float("inf")


def bfs1(start: Point, end: Point, points: set[Point]):
    distances = {start: 0}
    to_visit = deque([start])
    while to_visit:
        current = to_visit.popleft()
        if current == end:
            break
        for nxt in current.immediate_neighbors:
            if nxt not in distances and nxt in points:
                distances[nxt] = distances[current] + 1
                to_visit.append(nxt)
    return distances[end] if end in distances else None


@dataclass
class Workshop:
    name: str
    map_r: dict[Point, str]
    map: dict[Point, str]
    _shortest_paths: dict[frozenset[Direction], int] = None
    _mundane_points: set[Point] = None
    _nodes: set[Node] = None
    
    @property
    def mundane_points(self):
        if self._mundane_points is None:
            self._mundane_points = {p for p, b in self.map.items() if b \
                == '.'}
        return self._mundane_points
    
    @property
    def nodes(self) -> set[Node]:
        if self._nodes is None:
            nodes = set()
            for p in self.map_r:
                p_nodes = {
                    Node(frozenset([p, n])) if n in self.map_r else
                    Node(frozenset([p]), boundary=p.direction_of(n)) for n in 
                    p.immediate_neighbors
                }
                nodes.update(p_nodes)
            self._nodes = nodes
        return self._nodes
    
    def point_on_mundane_edge(self, direction: Direction) -> Point:
        match direction:
            case Direction.N:
                return min(self.mundane_points, key=lambda p: p.y)
            case Direction.E:
                return max(self.mundane_points, key=lambda p: p.x)
            case Direction.W:
                return min(self.mundane_points, key=lambda p: p.x)
            case Direction.S:
                return max(self.mundane_points, key=lambda p: p.y)    
        
    def points_on_edge(self, direction: Direction) -> set[Point]:
        if direction == Direction.W:
            min_x = float("inf")
            west_points = set()
            for p in self.map_r:
                if p.x < min_x:
                    min_x = p.x
                    west_points = {p}
                elif p.x == min_x:
                    west_points.add(p)
            return west_points
        elif direction == Direction.E:
            max_x = float("-inf")
            east_points = set()
            for p in self.map_r:
                if p.x > max_x:
                    max_x = p.x
                    east_points = {p}
                elif p.x == max_x:
                    east_points.add(p)
            return east_points
        elif direction == Direction.N:
            min_y = float("inf")
            north_points = set()
            for p in self.map_r:
                if p.y < min_y:
                    min_y = p.y
                    north_points = {p}
                elif p.y == min_y:
                    north_points.add(p)
            return north_points
        elif direction == Direction.S:
            max_y = float("-inf")
            south_points = set()
            for p in self.map_r:
                if p.y > max_y:
                    max_y = p.y
                    south_points = {p}
                elif p.y == max_y:
                    south_points.add(p)
            return south_points  
        else:
            raise ValueError
    
    @property
    def shortest_paths(self):
        if self._shortest_paths is None:
            self._shortest_paths = {}
            for dp, ds in PAIRS.items():
                d1, d2 = ds
                p1 = self.point_on_mundane_edge(d1)
                p2 = self.point_on_mundane_edge(d2)
                dist = bfs1(p1, p2, self.mundane_points)
                if dist is not None:
                    self._shortest_paths[ds] = dist + 1
                else:
                    self._shortest_paths[ds] = None
        return self._shortest_paths
    
    def shortest_path_edge_to_edge(self, 
                                   d1: Direction, 
                                   d2: Direction, 
                                   network: Network):
        edge_nodes1 = {Node(frozenset([p]), d1) for p in self.points_on_edge(
            d1)}
        edge_nodes2 = {Node(frozenset([p]), d2) for p in self.points_on_edge(
            d2)}
        dist = float("inf")
        for p in edge_nodes1:
            dist = min(bfs2(p, edge_nodes2, network), dist)
        return dist
            
    @classmethod
    def from_strings(cls, strings: list[str]) -> 'Workshop':
        mundane_section = False
        recursive_section = False
        mundane = {}
        recursive = {}
        name = ''
        offset = 0
        recursive_offset = 0
        for i, line in enumerate(strings):
            if ('#' in line or '.' in line) and not mundane_section:
                mundane_section = True
                offset = i
            if line.isalnum() and not recursive_section:
                recursive_section = True
                recursive_offset = i
            if 'Room' in line:
                name = line.split("\"")[1]
            if '#' in line or '.' in line:
                for j, c in enumerate(line):
                    p = Point(j, i-offset)
                    mundane[p] = c
            if line.isalnum():
                for j, c in enumerate(line):
                    p = Point(j, i-recursive_offset)
                    recursive[p] = c
        return cls(name, recursive, mundane)
    
    def build_network_from(self, others: list[Workshop]):
        ws_dict = {o.name: o.shortest_paths for o in others}
        ws_dict[self.name] = self.shortest_paths
        nodes = set()
        for point, wsn in self.map_r.items():
            for n in point.points_in_directions(COMPASS):
                if n in self.map_r:
                    nodes.add(Node(frozenset([point, n])))
                else:
                    nodes.add(Node(frozenset([point])))
        all_workshops = {o.name: o for o in others}
        all_workshops[self.name] = self
        return Network(nodes, all_workshops, self.map_r)
     
        
def part1(input_: InputType) -> int:
    data = parse_file(input_)
    batch = []
    workshops = {}
    for i, line in enumerate(data):
        if 'Room' in line and i>0:
            ws = Workshop.from_strings(batch)
            workshops[ws.name] = ws
            batch = []
        batch.append(line)
    ws = Workshop.from_strings(batch)
    workshops[ws.name] = ws
    #network = Network.from_workshops(workshops)
    for recursion in range(8):
        print(recursion)
        next_shortest_paths = {}
        for name, ws in workshops.items():
            next_shortest_paths[name] = {}
            network = ws.build_network_from([o for o in workshops.values() 
                                             if o != ws])
            for dp in PAIRS.values():
                next_shortest_paths[name][dp] = ws.shortest_path_edge_to_edge(
                    *dp, network
                )
        for name, short_paths in next_shortest_paths.items(): 
            workshops[name]._shortest_paths = next_shortest_paths[name]
    network = workshops['T'].build_network_from([o for o in workshops.values() if o != workshops['T']])
    return workshops['T'].shortest_path_edge_to_edge(Direction.W, 
                                                     Direction.E, network) - 1


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
