import re
from functools import cache
from typing import Tuple
from fractions import Fraction

from days import AOCDay, day


@day(7)
class Day7(AOCDay):
    print_debug = ""
    test_input = """A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B""".split("\n")

    # Simple recursive path traversal for part 1
    @cache
    def resolve(self, instruction) -> Tuple[int, int]:
        match instruction[0]:
            case "exact":
                return instruction[1], instruction[2]
            case "offset":
                start_pos = self.resolve(self.instructions[instruction[1]])
                return start_pos[0] + instruction[2], start_pos[1] + instruction[3]
            case "between":
                pos_a = self.resolve(self.instructions[instruction[1]])
                pos_b = self.resolve(self.instructions[instruction[2]])
                return (pos_a[0] + pos_b[0]) // 2, (pos_a[1] + pos_b[1]) // 2
            case _:
                raise ValueError(f"Unknown instruction type: {instruction[0]}")

    def part1(self, input_data):
        self.instructions = {}
        for line in input_data:
            if match := re.match(r"([A-Z]+) is at (\d+),(\d+)", line):
                # Exact at (x, y)
                self.instructions[match.group(1)] = ("exact", int(match.group(2)), int(match.group(3)))
            elif match := re.match(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)", line):
                # Offset from B by (x, y)
                self.instructions[match.group(1)] = ("offset", match.group(4), int(match.group(2)), int(match.group(3)))
            elif match := re.match(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
                # Halfway between B and C
                self.instructions[match.group(1)] = ("between", match.group(2), match.group(3))

        shovel_pos = self.resolve(self.instructions["SHOVEL"])
        yield f"{shovel_pos[0]},{shovel_pos[1]}"

    # Gaussian multiplication needed for part 2
    def reduce_equation(self, row, x, y):
        for pivot, (other, ox, oy) in self.pivots.items():
            if pivot not in row:
                continue
            factor = row[pivot]
            for name, coefficient in other.items():
                row[name] = row.get(name, 0) - factor * coefficient
                if row[name] == 0:
                    del row[name]
            x -= factor * ox
            y -= factor * oy
        return row, x, y

    def add_equation(self, row, x, y):
        row = {
            name: Fraction(coefficient)
            for name, coefficient in row.items() if coefficient
        }
        row, x, y = self.reduce_equation(row, Fraction(x), Fraction(y))
        if not row:
            if x or y:
                raise ValueError("Invalid equations")
            return

        pivot = next(iter(row))
        factor = row[pivot]

        row = {
            name: coefficient / factor
            for name, coefficient in row.items()
        }
        self.pivots[pivot] = (row, x / factor, y / factor)

    def part2(self, input_data):
        # Compute the pivots
        self.pivots: dict[str, tuple[dict, float|int, float|int]] = {}
        for line in input_data:
            if match := re.match(r"([A-Z]+) is at (\d+),(\d+)", line):
                # Exact at (x, y) --
                self.add_equation({match.group(1): 1}, int(match.group(2)), int(match.group(3)))
            elif match := re.match(r"([A-Z]+) is ([+-]\d+),([+-]\d+) from ([A-Z]+)", line):
                # Offset from B by (x, y)
                row = {match.group(1): 1}
                row[match.group(4)] = row.get(match.group(4), 0) - 1
                self.add_equation(row, int(match.group(2)), int(match.group(3)))
            elif match := re.match(r"([A-Z]+) is between ([A-Z]+) and ([A-Z]+)", line):
                # Halfway between B and C
                row = {match.group(1): 2}
                row[match.group(2)] = row.get(match.group(2), 0) - 1
                row[match.group(3)] = row.get(match.group(3), 0) - 1
                self.add_equation(row, 0, 0)
            else:
                raise ValueError(f"Unknown instruction: '{line}'")

        # Get the result
        remaining, x, y = self.reduce_equation({'X': Fraction(1)}, Fraction(0), Fraction(0))
        self.debug((remaining, x, y))
        if remaining:
            raise ValueError("Invalid equations")
        yield f"{-x},{-y}"
