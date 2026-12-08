from aoc import InputType, parse_file


def create_password_clever(seed: str, number: int, length: int) -> str:
    start_index = number - 1 + 100000000000000
    password = ""
    string = seed
    i = 0
    while len(string) < length:
        end = string[i:i+i+1]
        string = string + end[::-1]
        i += 1
    block = string

    return password


def create_password_naive(seed: str, number: int, length: int) -> str:
    start_index = number - 1
    password = ""
    string = seed
    i = 0
    while len(password) < length:
        end = string[i:i+i+1]
        string = string + end[::-1]
        if len(string) > start_index+1+length:
            password = string[start_index:start_index+length]
        i += 1

    return password


def part1(input_: InputType) -> str:
    data = parse_file(input_)
    seed = ''
    start_index = 0
    length = 0
    for row in data:
        if 'Seed' in row:
            seed = row.replace('Seed: ', '').strip()
        elif 'start' in row:
            start_index = int(row.replace('Password start: ', '').strip())
        elif 'length' in row:
            length = int(row.replace('Password length: ', '').strip())
        else:
            raise ValueError(f"Unexpected row: {row}")
    password = create_password_naive(seed, start_index, length)
    return password


def part2(input_: InputType) -> int:
    data = parse_file(input_)
    return 0


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.EXAMPLE)}')
