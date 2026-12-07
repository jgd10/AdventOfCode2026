from aoc import InputType, parse_file, Vector, timer
from typing import Callable
from sympy.parsing.sympy_parser import parse_expr
import sympy as sym



@timer()
def part1(input_: InputType) -> int:
    data = parse_file(input_)
    funcs = {}  # type: dict[str, Callable]
    for i, row in enumerate(data):
        if 'is at' in row:
            loc, point = row.split('is at')
            funcs[loc.strip()] = lambda p0=point: Vector.from_str(p0.strip())
        elif 'is between' in row:
            loc, points = row.split('is between')
            point1, point2 = points.split(' and ')
            point1 = point1.strip()
            point2 = point2.strip()
            funcs[loc.strip()] = lambda p1=point1, p2=point2: funcs[p1]().midpoint_between(funcs[p2]())
        elif 'from' in row:
            loc, rest = row.split('is')
            dist, point = rest.split(' from ')
            point = point.strip()
            dist = dist.strip()
            funcs[loc.strip()] = lambda d=dist, p=point: funcs[p]() + Vector.from_str(d)

    return funcs['SHOVEL']().as_string()


@timer()
def part2(input_: InputType) -> str:
    data = parse_file(input_)
    equations = []
    vars = set()
    for i, row in enumerate(data):
        if 'is at' in row:
            loc, point = row.split('is at')
            v = Vector.from_str(point.strip())
            vars.add(f'{loc.strip()}x')
            vars.add(f'{loc.strip()}y')
            eqx = f'{v.x}'
            eqy = f'{v.y}'
            equations.append((eqx, f'{loc.strip()}x'))
            equations.append((eqy, f'{loc.strip()}y'))
        elif 'is between' in row:
            loc, points = row.split('is between')
            point1, point2 = points.split(' and ')
            loc = loc.strip()
            point1 = point1.strip()
            point2 = point2.strip()

            vars.add(f'{loc}x')
            vars.add(f'{loc}y')
            vars.add(f'{point1}x')
            vars.add(f'{point1}y')
            vars.add(f'{point2}x')
            vars.add(f'{point2}y')
            eqx = f'({point1}x + {point2}x)/2'
            eqy = f'({point1}y + {point2}y)/2'
            equations.append((eqx, f'{loc}x'))
            equations.append((eqy, f'{loc}y'))
        elif 'from' in row:
            loc, rest = row.split('is')
            dist, point = rest.split(' from ')
            loc = loc.strip()
            point = point.strip()
            dist = dist.strip()
            v = Vector.from_str(dist)
            vars.add(f'{loc}x')
            vars.add(f'{loc}y')
            vars.add(f'{point}x')
            vars.add(f'{point}y')
            eqx = f'{point}x + {v.x}'
            eqy = f'{point}y + {v.y}'
            equations.append((eqx, f'{loc}x'))
            equations.append((eqy, f'{loc}y'))

    # Solve the equations
    sym_vars = sym.symbols(list(vars))
    sym_eqs = []
    for eq, ans in equations:
        sym_eqs.append(sym.Eq(parse_expr(eq), sym.Symbol(ans)))

    solutions = sym.solve(sym_eqs, sym_vars)
    return f'{solutions[sym.Symbol("Xx")]},{solutions[sym.Symbol("Xy")]}'


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
