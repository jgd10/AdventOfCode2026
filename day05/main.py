import functools
from dataclasses import dataclass
from typing import Any

from aoc import InputType, parse_file, generate_combinations_up_to_n, timer
from enum import Enum



class Command(Enum):
    OCTAL = 'OCTAL'
    MULTIPLY = 'MULTIPLY'
    APPEND = 'APPEND'
    REMOVE = 'REMOVE'
    REPLACE = 'REPLACE'
    FLOOR_DIVIDE = 'FLOOR_DIVIDE'


@dataclass(frozen=True)
class CommandValue:
    command: Command
    args: tuple[Any, ...]

    @property
    def start(self) -> bool:
        if self.command == Command.APPEND:
            return True
        elif self.command == Command.REPLACE and self.args[0] != '0':
            return True
        return False


@dataclass(frozen=True)
class Microwave:
    display: str = '0'

    @property
    def max_digits(self):
        return len(self.display) == 4

    @property
    def number(self):
        return int(self.display)

    def apply_octal(self) -> str:
        result = oct(self.number)[2:]
        if len(result) > 4:
            return self.display
        return result

    def apply_multiply(self, factor: int):
        result = str(self.number * factor)
        if len(result) > 4:
            return self.display
        return result

    def append_digit(self, digit: str):
        result = self.display + digit
        if len(result) > 4:
            return self.display
        return result

    def remove_digit(self):
        result = self.display[:-1]
        if not result:
            return "0"
        return result

    def replace_digit(self, a: str, b: str):
        return self.display.replace(a, b)

    def floor_divide(self, number: int):
        result = str(self.number // number)
        if len(result) > 4:
            return self.display
        return result


def parse_commands(commands: list[str]) -> list[CommandValue]:
    parsed_commands = []
    for command in commands:
        if '[oct]' in command:
            parsed_commands.append(CommandValue(Command.OCTAL, ()))
        elif '[bksp]' in command:
            parsed_commands.append(CommandValue(Command.REMOVE, ()))
        elif '[*' in command:
            factor = int(command.split('[*')[1].split(']')[0])
            parsed_commands.append(CommandValue(Command.MULTIPLY, (factor,)))
        elif '[/' in command:
            number = int(command.split('[/')[1].split(']')[0])
            parsed_commands.append(CommandValue(Command.FLOOR_DIVIDE, (number,)))
        elif '->' in command:
            command = command.replace('[', '').replace(']', '')
            a, b = command.split('->')
            parsed_commands.append(CommandValue(Command.REPLACE, (a, b)))
        else:
            command = command.replace('[', '').replace(']', '')
            parsed_commands.append(CommandValue(Command.APPEND, (command,)))
    return parsed_commands


@timer()
def part1(input_: InputType) -> int:
    data = parse_file(input_)
    commands = parse_commands(data[0].split(' '))
    numbers = set()
    for command_set in generate_combinations_up_to_n(commands, 3):
        cmds = (c for c in command_set)
        numbers.add(apply_commands(cmds))

    return sum(numbers)


@functools.lru_cache(maxsize=None)
def apply_commands(command_set: tuple[CommandValue, ...]) -> int:
    microwave = Microwave()
    for command_value in command_set:
        microwave = Microwave(apply_command(command_value, microwave))
    return microwave.number


@functools.lru_cache(maxsize=None)
def apply_command(command_value: CommandValue, microwave: Microwave) -> str:
    args = command_value.args
    command = command_value.command
    if command == Command.OCTAL:
        return microwave.apply_octal()
    elif command == Command.MULTIPLY:
        return microwave.apply_multiply(*args)
    elif command == Command.APPEND:
        return microwave.append_digit(*args)
    elif command == Command.REMOVE:
        return microwave.remove_digit()
    elif command == Command.REPLACE:
        return microwave.replace_digit(*args)
    elif command == Command.FLOOR_DIVIDE:
        return microwave.floor_divide(*args)
    raise ValueError


@timer()
def part2(input_: InputType) -> int:
    data = parse_file(input_)
    commands = parse_commands(data[0].split(' '))
    numbers = {0}
    saved_sum = 0
    while True:
        new_numbers = set()
        for number in numbers:
            if number == 0:
                next_commands = {cmd for cmd in commands if cmd.start}
            else:
                next_commands = commands
            for cmd in next_commands:
                value = int(apply_command(cmd, Microwave(str(number))))
                new_numbers.add(value)
        numbers.update(new_numbers)
        if new_numbers.issubset(numbers):
            if saved_sum == sum(numbers):
                break
            saved_sum = sum(numbers)
    return sum(numbers)


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
