from dataclasses import dataclass
from aoc import InputType, parse_file, Interval, IntervalCollection, timer
from enum import Enum


class Operation(Enum):
    ADD = 1
    SUBTRACT = 2


class Conditional(Enum):
    LESS_THAN = 1
    GREATER_THAN = 2


@dataclass(frozen=True)
class Instruction:
    const: int
    conditional: Conditional = None
    comparative: int = None
    operation: Operation = None

    def __str__(self):
        match [self.operation, self.conditional]:
            case [Operation.ADD, Conditional.LESS_THAN]:
                return f"x1 = x0 + {self.const} if x0 < {self.comparative}"
            case [Operation.ADD, Conditional.GREATER_THAN]:
                return f"x1 = x0 + {self.const} if x0 > {self.comparative}"
            case [Operation.SUBTRACT, Conditional.LESS_THAN]:
                return f"x1 = {self.const} - x0 if x0 < {self.comparative}"
            case [Operation.SUBTRACT, Conditional.GREATER_THAN]:
                return f"x1 = {self.const} - x0 if x0 > {self.comparative}"
            case [Operation.ADD, None]:
                return f"x1 = x0 + {self.const}"
            case [Operation.SUBTRACT, None]:
                return f"x1 = {self.const} - x0"
            case _:
                raise ValueError

    def check_conditional(self, value: int) -> bool:
        if self.conditional == Conditional.LESS_THAN:
            return value < self.comparative
        elif self.conditional == Conditional.GREATER_THAN:
            return value > self.comparative
        else:
            raise ValueError(f"Invalid conditional: {self.conditional}")

    def apply(self, value: int) -> int:
        if self.conditional is not None and not self.check_conditional(value):
            return value
        else:
            return self.apply_conditional(value)

    def apply_conditional(self, value: int) -> int:
        if self.operation == Operation.ADD:
            return value + self.const
        elif self.operation == Operation.SUBTRACT:
            return self.const - value
        else:
            raise ValueError(f"Invalid operation: {self.operation}")

    def apply_inverted(self, value: int) -> int:
        if self.operation == Operation.SUBTRACT:
            return self.const - value
        elif self.operation == Operation.ADD:
            return value - self.const
        else:
            raise ValueError(f"Invalid operation: {self.operation}")

    def values_that_can_get_(self, value: int) -> list[int]:
        if self.conditional is None:
            return [self.apply_inverted(value)]
        v1 = self.apply_inverted(value)
        if self.conditional == Conditional.LESS_THAN:
            values = []
            if v1 < self.comparative:
                values.append(v1)
            if value >= self.comparative:
                values.append(value)
        elif self.conditional == Conditional.GREATER_THAN:
            values = []
            if v1 > self.comparative:
                values.append(v1)
            if value <= self.comparative:
                values.append(value)
        else:
            raise ValueError(f"Invalid conditional: {self.conditional}")
        return values

    def apply_inverted_interval(self, value: Interval) -> Interval:
        if self.operation == Operation.SUBTRACT:
            return Interval(self.const - value.end, self.const - value.start)
        elif self.operation == Operation.ADD:
            return Interval(value.start - self.const, value.end - self.const)
        else:
            raise ValueError(f"Invalid operation: {self.operation}")

    def values_that_can_get_interval(self, v1: Interval) -> list[Interval]:
        v0 = self.apply_inverted_interval(v1)
        if self.conditional is None:
            return [v0]
        c = self.comparative
        values = []
        if self.conditional == Conditional.LESS_THAN:
            # passthrough: rule didn't fire, so x0 == x1 and x0 >= c
            lo, hi = max(v1.start, c), v1.end
            if lo <= hi:
                values.append(Interval(lo, hi))
            # transformed: rule fired, so x0 in v0 and x0 <= c - 1
            lo, hi = v0.start, min(v0.end, c - 1)
            if lo <= hi:
                values.append(Interval(lo, hi))

        elif self.conditional == Conditional.GREATER_THAN:
            # passthrough: rule didn't fire, so x0 == x1 and x0 <= c
            lo, hi = v1.start, min(v1.end, c)
            if lo <= hi:
                values.append(Interval(lo, hi))
            # transformed: rule fired, so x0 in v0 and x0 >= c - 1
            lo, hi = max(v0.start, c + 1), v0.end
            if lo <= hi:
                values.append(Interval(lo, hi))
        else:
            raise ValueError(f"Invalid conditional: {self.conditional}")
        return values


def parse_input(rows: list[str]) -> list[Instruction]:
    instructions = []
    for row in rows:
        c, cond, comparative, op = None, None, None, None
        parts = row.split()
        operation = parts[3]
        if operation == '+':
            op = Operation.ADD
            c = int(parts[4])
        elif operation == '-':
            op = Operation.SUBTRACT
            c = int(parts[2])
        else:
            raise ValueError(f"Invalid operation: {operation}")
        if len(parts) > 5:
            conditional = parts[7]
            comparative = int(parts[8])
            if conditional == '<':
                cond = Conditional.LESS_THAN
            elif conditional == '>':
                cond = Conditional.GREATER_THAN
            else:
                raise ValueError(f"Invalid conditional: {conditional}")
        instructions.append(
            Instruction(const=c,
                        conditional=cond,
                        comparative=comparative,
                        operation=op
                        )
        )

    return instructions

@timer()
def part1(input_: InputType) -> int:
    data = parse_file(input_)
    instructions = parse_input(data)
    value = 2026
    for instruction in instructions:
        value = instruction.apply(value)
    return value


@timer()
def part2(input_: InputType) -> int:
    data = parse_file(input_)
    instructions = list(reversed(parse_input(data)))
    int_col = IntervalCollection({Interval(2026, 2026)})
    for i, instruction in enumerate(instructions):
        new_values = set()
        for v in int_col.intervals:
            vs = instruction.values_that_can_get_interval(v)
            new_values.update(set(vs))
        int_col2 = IntervalCollection(new_values)
        if int_col2 != int_col:
            int_col2.consolidate_intervals_fast()
        int_col = int_col2
    return int_col.total_count()


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
