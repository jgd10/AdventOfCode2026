import math
import pathlib
from dataclasses import dataclass
from enum import Enum
from functools import wraps
from time import time
from PIL import Image
from pathlib import Path
import imageio.v2 as imageio
import numpy as np
from itertools import chain, product
from typing import Iterable, Any
from pyvis.network import Network as PVNetwork
import networkx as nx
from functools import wraps
from time import perf_counter
from collections import defaultdict


AOC_BLUE_RGB = (15, 15, 35)
AOC_BLUE_HEX = '#0f0f23'
AOC_GOLD_RGB = (255, 255, 100)
AOC_GOLD_HEX = '#ffff64'
AOC_GREEN_RGB = (0, 153, 0)
AOC_GREEN_HEX = '#009900'
RED = (160, 65, 65)
ORANGE = (175, 105, 50)
YELLOW = (165, 145, 65)
GREEN = (75, 135, 85)
BLUE = (65, 105, 155)
VIOLET = (115, 75, 145)
GRAY = (105, 110, 115)


def visualise_network(network: nx.Graph):
    nt = PVNetwork(height='750px', width='100%',
                   select_menu = True,
                   filter_menu = True)
    nt.show_buttons(filter_=["physics"])
    nt.from_nx(network)
    nt.show('nx.html', notebook=False)


def generate_combinations_up_to_n(c: Iterable[Any], n: int):
    """Generate all combinations of elements in c up to length n."""
    for i in range(1, n + 1):
        yield from chain.from_iterable(
            product(c, repeat=r) for r in range(1, i + 1)
        )


def create_gif_from_images(images: list[Path], fname: str = "animation.gif",
                           duration: int = 100, loop: int = 0):
    frames = [Image.open(f).convert("RGB") for f in images]
    print(f'Creating GIF with {len(frames)} frames, duration={duration} ms, loop={loop}')
    frames[0].save(
        fname,
        save_all=True,
        append_images=frames[1:],
        duration=duration,  # 500 ms = 0.5 seconds
        loop=loop          # Loop indefinitely
    )
    with Image.open(fname) as gif:
        frame_count = getattr(gif, "n_frames", 1)
        print("Frames:", frame_count)
        for i in range(min(10, frame_count)):
            gif.seek(i)
            print(f"Frame {i}: {gif.info.get('duration')} ms")


def create_mp4_from_images(
    images: list[Path],
    fname: str = "animation.mp4",
    duration: int = 200
):
    if not images:
        raise ValueError("No images provided")
    if duration <= 0:
        raise ValueError("duration must be positive")

    fps = 1000 / duration

    print(f"Creating MP4 with {len(images)} frames, FPS={fps:.2f}")

    writer = imageio.get_writer(
        fname,
        fps=fps,
        codec="libx264",
        pixelformat="yuv420p",
        quality=10,
        macro_block_size=2
    )
    try:
        for image in images:
            with Image.open(image) as img:
                frame = np.asarray(img.convert("RGB"))
                writer.append_data(frame)
    finally:
        writer.close()

    print(f"Saved MP4: {fname}")


def chunk_list(lst, n):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst), n):
        yield lst[i:i + n]


def chunk_string(s, n):
    """Yield successive n-sized chunks from s."""
    for i in range(0, len(s), n):
        yield s[i:i + n]


def chunk_pairs(lst):
    """Yield successive n-sized chunks from lst."""
    for i in range(0, len(lst)-1, 1):
        yield lst[i:i + 2]


class TimeUnit(Enum):
    s = 1
    ms = 2
    us = 3
    min = 4
    hr = 5


# Based on https://stackoverflow.com/questions/1622943/timeit-versus-timing-decorator
def timer(unit: TimeUnit = TimeUnit.s, display_args: bool = False):
    def timing(f):
        @wraps(f)
        def wrap(*args, **kw):
            ts = time()
            result = f(*args, **kw)
            te = time()
            time_string = ''
            match unit:
                case TimeUnit.s:
                    time_string = f'{te - ts:.4f} s'
                case TimeUnit.ms:
                    time_string = f'{1000*(te - ts):.4f} ms'
                case TimeUnit.us:
                    time_string = f'{1000000*(te - ts):.4f} us'
                case TimeUnit.min:
                    time_string = f'{(te - ts)/60.:.4f} min'
                case TimeUnit.hr:
                    time_string = f'{(te - ts)/3600.:.4f} hr'
                case _:
                    raise ValueError
            if display_args:
                print(f'func:{f.__name__} args:{args}{kw} took: {time_string}')
            else:
                print(f'func:{f.__name__} took: {time_string}')

            return result
        return wrap
    return timing


class InputType(Enum):
    INPUT = 0,
    EXAMPLE = 1,
    EXAMPLE2 = 2,
    EXAMPLE3 = 3,
    EXAMPLE4 = 4,
    EXAMPLE5 = 5,
    EXAMPLE6 = 6,
    EXAMPLE7 = 7,
    EXAMPLE8 = 8,


class Direction(Enum):
    N = 1
    E = 2
    W = 3
    S = 4

    def rotate_clockwise(self):
        match self:
            case Direction.N:
                return Direction.E
            case Direction.E:
                return Direction.S
            case Direction.S:
                return Direction.W
            case Direction.W:
                return Direction.N
            case _:
                raise ValueError

    def rotate_anticlockwise(self):
        match self:
            case Direction.N:
                return Direction.W
            case Direction.E:
                return Direction.N
            case Direction.S:
                return Direction.E
            case Direction.W:
                return Direction.S
            case _:
                raise ValueError


@dataclass(frozen=True)
class Point:
    x: int
    y: int
    id: int = 0

    def diff(self, other: 'Point'):
        return Point(self.x - other.x, self.y - other.y)

    @property
    def length(self):
        return abs(self.x) + abs(self.y)

    def point_in_direction(self, direction: Direction) -> 'Point':
        match direction:
            case Direction.N:
                return Point(self.x, self.y-1)
            case Direction.E:
                return Point(self.x+1, self.y)
            case Direction.W:
                return Point(self.x-1, self.y)
            case Direction.S:
                return Point(self.x, self.y+1)
            case _:
                raise ValueError
    
    def points_in_directions(self, directions: list[Direction]) -> list[
        'Point']:
        return [self.point_in_direction(direction) for direction in directions]

    def direction_of(self, other: 'Point') -> Direction:
        if self.x == other.x:
            if self.y < other.y:
                return Direction.S
            elif self.y > other.y:
                return Direction.N
        elif self.y == other.y:
            if self.x < other.x:
                return Direction.E
            elif self.x > other.x:
                return Direction.W
        raise ValueError(f'Points {self} and {other} are not aligned in a cardinal direction.')

    @property
    def size(self):
        return int(math.sqrt(self.x**2 + self.y**2))

    @property
    def immediate_neighbors(self):
        return {Point(self.x, self.y-1),
                Point(self.x, self.y+1),
                Point(self.x-1, self.y),
                Point(self.x+1, self.y)}

    @property
    def east_west_neighbors(self):
        return [Point(self.x-1, self.y),
                Point(self.x+1, self.y)]

    @property
    def north_south_neighbors(self):
        return [Point(self.x, self.y-1),
                Point(self.x, self.y+1)]

    @property
    def south_west_neighbors(self):
        return [Point(self.x, self.y+1),
                Point(self.x-1, self.y)]

    @property
    def south_east_neighbors(self):
        return [Point(self.x, self.y+1),
                Point(self.x+1, self.y)]

    @property
    def north_west_neighbors(self):
        return [Point(self.x, self.y-1),
                Point(self.x-1, self.y)]

    @property
    def north_east_neighbors(self):
        return [Point(self.x, self.y-1),
                Point(self.x+1, self.y)]

    def immediate_neighbors_after(self, steps: int):
        if steps < 1:
            return set()
        step = 1
        new = set()
        results = self.immediate_neighbors
        while step <= steps:
            new = set()
            for p in results:
                new.update(p.immediate_neighbors)
            results = new
            step += 1
        return new


    @property
    def diagonal_neighbors(self):
        return {Point(self.x + 1, self.y - 1),
                Point(self.x + 1, self.y + 1),
                Point(self.x - 1, self.y - 1),
                Point(self.x - 1, self.y + 1)}

    @property
    def all_neighbors(self):
        new = set()
        new.update(self.immediate_neighbors)
        new.update(self.diagonal_neighbors)
        return new


def parse_file(input_type: InputType):
    match input_type:
        case InputType.INPUT:
            filepath = './input.txt'
        case InputType.EXAMPLE:
            filepath = './example.txt'
        case InputType.EXAMPLE2:
            filepath = './example2.txt'
        case InputType.EXAMPLE3:
            filepath = './example3.txt'
        case InputType.EXAMPLE4:
            filepath = './example4.txt'
        case InputType.EXAMPLE5:
            filepath = './example5.txt'
        case InputType.EXAMPLE6:
            filepath = './example6.txt'
        case InputType.EXAMPLE7:
            filepath = './example7.txt'
        case InputType.EXAMPLE8:
            filepath = './example8.txt'
        case _:
            raise ValueError

    with open(filepath) as f:
        data = [s.strip('\n') for s in f.readlines()]

    return data

class Direction8(Enum):
    N = 0
    NE = 1
    E = 2
    SE = 3
    S = 4
    SW = 5
    W = 6
    NW = 7


def get_last_index(a: list | tuple) -> int:
  for i, e in enumerate(reversed(a)):
    if e is not None:
      return len(a) - i - 1
  return -1


def scalar_digit_multiply(number: tuple[int, ...], digit: int):
    result = []
    carry = 0
    for n in reversed(number):
        ans = str(n * digit + carry)
        if len(ans) > 1:
            carry = int(ans[:-1])
            ans = ans[-1]
        else:
            carry = 0
        result.insert(0, int(ans))
    if carry > 0:
        result.insert(0, carry)
    return result


def long_sum(data: list[list[int]]) -> tuple[int, ...]:
    carry = 0
    result = []
    while any([len(row) > 0 for row in data]):
        total = sum([row.pop() for row in data if len(row) > 0])
        ans = str(total + carry)
        if len(ans) > 1:
            carry = int(ans[:-1])
            ans = ans[-1]
        else:
            carry = 0
        result.insert(0, int(ans))
    if carry > 0:
        result.insert(0, carry)
    return tuple(result)


def long_multiply(num1: tuple[int, ...], num2: tuple[int, ...]) -> tuple[int, ...]:
    """Long multiplication.

    Equivalent to,

        num1
    x   num2
    --------
    ........
    --------

    :param num1:
    :param num2:
    :return:
    """
    results = []
    for i, n in enumerate(reversed(num2)):
        result = scalar_digit_multiply(num1, n)
        result.extend([0 for _ in range(i)])
        results.append(result)

    return long_sum(results)


@dataclass(frozen=True)
class Vector:
    x: int
    y: int

    @classmethod
    def from_str(cls, string: str):
        nums = string.split(',')
        return cls(int(nums[0]), int(nums[1]))

    @classmethod
    def zero(cls):
        return cls(0, 0)

    def as_string(self):
        return f'{self.x},{self.y}'

    def area(self):
        return abs(self.x * self.y)

    def length_squared(self):
        return self.x * self.x + self.y * self.y

    def length(self):
        return math.sqrt(self.length_squared())

    def rectangle_area(self, other: 'Vector') -> int:
        delta_x = abs(self.x - other.x) + 1
        delta_y = abs(self.y - other.y) + 1
        return delta_x * delta_y

    def rectangle_points(self, other: 'Vector') -> set['Vector']:
        xmin = min(self.x, other.x)
        xmax = max(self.x, other.x)
        ymin = min(self.y, other.y)
        ymax = max(self.y, other.y)
        vectors = set()
        for x in range(xmin, xmax + 1):
            for y in range(ymin, ymax + 1):
                vectors.add(Vector(x, y))
        return vectors

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __add__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __sub__(self, other):
        return Vector(self.x - other.x, self.y - other.y)

    def __rsub__(self, other):
        return Vector(other.x - self.x, other.y - self.y)

    def __radd__(self, other):
        return Vector(self.x + other.x, self.y + other.y)

    def __mul__(self, other: 'int | Vector'):
        if isinstance(other, int):
            return Vector(self.x * other, self.y * other)
        else:
            raise NotImplementedError

    def __mod__(self, other: 'int | Vector'):
        if isinstance(other, int):
            return Vector(self.x % other, self.y % other)
        else:
            return Vector(self.x % other.x, self.y % other.y)

    def greatest_common_divisor(self, other: 'int | Vector'):
        if isinstance(other, int):
            return Vector(math.gcd(self.x, other),
                          math.gcd(self.y, other))
        else:
            return Vector(math.gcd(self.x, other.x),
                          math.gcd(self.y, other.y))

    def midpoint_between(self, other: 'Vector') -> 'Vector':
        return Vector((self.x + other.x) // 2, (self.y + other.y) // 2)


def visualise(points: dict[Point, str], filepath: pathlib.Path = None,
              print_: bool = False):
    xmax = max({p.x for p in points})
    ymax = max({p.y for p in points})
    data = [['.' for __ in range(xmax)] for _ in range(ymax)]
    for i in range(xmax):
        for j in range(ymax):
            p = Point(i, j)
            string = points[p]
            data[j][i] = string
    rows = [''.join(row) for row in data]
    string = '\n'.join(rows)
    if print_ is True:
        print(string)
    if filepath is not None:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(string)


@dataclass(frozen=True)
class Interval:
    start: int
    end: int

    def length(self) -> int:
        return self.end - self.start + 1

    def overlaps(self,
                 other: 'Interval') -> bool:
        return self.start <= other.end and self.end >= other.start

    def is_adjacent(self, other: 'Interval') -> bool:
        return abs(self.end - other.start) == 1 or abs(self.start - other.end) == 1

    def combine(self, other: 'Interval') -> 'Interval':
        if not self.is_adjacent(other):
            raise ValueError
        new_start = min(self.start, other.start)
        new_end = max(self.end, other.end)
        return Interval(new_start, new_end)

    def is_in(self, value: int) -> bool:
        return self.start <= value <= self.end

    def combine_overlapping(self, other: 'Interval') -> 'Interval':
        new_start = min(self.start, other.start)
        new_end = max(self.end, other.end)
        return Interval(new_start, new_end)

    def calc_valid_count(self) -> int:
        return self.end - self.start + 1


@dataclass
class IntervalCollection:
    intervals: set[Interval]

    def total_count(self) -> int:
        return sum(interval.length() for interval in self.intervals)

    @property
    def count(self) -> int:
        return len(self.intervals)

    def add_interval(self, interval: Interval):
        initial_intervals = self.intervals.copy()
        overlaps = False
        for existing in initial_intervals:
            if existing.overlaps(interval):
                overlaps = True
                new = existing.combine_overlapping(interval)
                self.intervals.remove(existing)
                self.intervals.add(new)
            if existing.is_adjacent(interval):
                overlaps = True
                new = existing.combine(interval)
                self.intervals.remove(existing)
                self.intervals.add(new)
        if not overlaps:
            self.intervals.add(interval)

    def consolidate_intervals(self):
        num_intervals = self.count
        while True:
            self._consolidate_intervals_once()
            if self.count == num_intervals:
                break
            num_intervals = self.count

    def consolidate_intervals_fast(self):
        merged = []
        for iv in sorted(self.intervals, key=lambda x: x.start):
            if merged and iv.start <= merged[-1].end + 1:   # overlap or adjacent
                last = merged[-1]
                merged[-1] = Interval(last.start, max(last.end, iv.end))
            else:
                merged.append(iv)
        self.intervals = set(merged)

    def _consolidate_intervals_once(self):
        consolidated = IntervalCollection(set())
        for interval in self.intervals:
            consolidated.add_interval(interval)
        self.intervals = consolidated.intervals


@dataclass(frozen=True)
class Vector3D:
    x: int
    y: int
    z: int

    def distance(self, other):
        return ((self.x - other.x)**2
                + (self.y - other.y)**2
                + (self.z - other.z)**2)

    @classmethod
    def from_str(cls, string):
        nums = string.split(',')
        return cls(int(nums[0]), int(nums[1]), int(nums[2]))


stats = defaultdict(lambda: {"calls": 0, "total": 0.0, "runs": []})

def profile(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            elapsed = perf_counter() - start
            stats[func.__name__]["calls"] += 1
            stats[func.__name__]["total"] += elapsed
            #stats[func.__name__]["runs"].append(elapsed)
    return wrapper


def print_profile():
    print(f"{'Function':<25} {'Calls':>10} {'Total (s)':>12} {'Avg (ms)':>12}")

    for name, s in sorted(
        stats.items(),
        key=lambda x: x[1]["total"],
        reverse=True
    ):
        avg = s["total"] / s["calls"] * 1000
        print(f"{name:<25} {s['calls']:>10} {s['total']:>12.4f} {avg:>12.4f}")
        for i, run in enumerate(s["runs"], 1):
            print(f"    Run {i}: {run:.4f} s")
