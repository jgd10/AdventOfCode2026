import math
import pathlib

from aoc import InputType, parse_file, timer, TimeUnit, create_mp4_from_images
import paintbychar as pbc


def get_step(seed: str, i: int) -> int:
    a = 1
    b = -1
    c = 2*len(seed) - 2*(i-1) - 2
    step = -b/(2*a) + math.sqrt(b**2 - 4*a*c)/(2*a)
    step = int(step)
    return step


def function(seed: str, i: int) -> str:
    n = len(seed)
    if i < n:
        return seed[i]
    step = get_step(seed, i)
    this_step_start = n + step*(step-1)//2
    k = i - (this_step_start - 1)
    prev_index = 2 * step - k - 1
    return function(seed, prev_index)


def create_password_clever(seed: str, number: int, length: int) -> str:
    start_index = number - 1
    answer = []
    #start_index
    for i in range(start_index, start_index + length):
        char = function(seed, i)
        answer.append(char)
    return ''.join(answer)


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


@timer(TimeUnit.ms)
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


@timer(TimeUnit.ms)
def part2(input_: InputType) -> str:
    data = parse_file(input_)
    seed = ''
    length = 0
    start_index = 0
    for row in data:
        if 'Seed' in row:
            seed = row.replace('Seed: ', '').strip()
        elif 'start' in row:
            start_index = int(row.replace('Password start: ', '').strip())
        elif 'length' in row:
            length = int(row.replace('Password length: ', '').strip())
        else:
            raise ValueError(f"Unexpected row: {row}")
    start_index += 100000000000000
    password = create_password_clever(seed, start_index, length)
    return password


def animate_images():
    images = [_ for _ in pathlib.Path('./dataviz').glob('day08_visualisation_*.png')]
    create_mp4_from_images(images,
                           './dataviz/day08_visualisation.mp4',
                           duration=30)


def visualise(seed: str):
    for j in range(1000):
        string = create_password_clever(seed, j, 100)
        lines = [string]*100
        data = '\n'.join(lines)
        values = pbc.get_colormap_dict('viridis')
        img = pbc.string_to_image(data, value_colors=values)
        pbc.save_image(img,
                       f'./dataviz/day08_visualisation_{j:04}.png')


if __name__ == "__main__":
    print(f'Part 1: {part1(InputType.INPUT)}')
    print(f'Part 2: {part2(InputType.INPUT)}')
    visualise('0123456789')
    animate_images()
