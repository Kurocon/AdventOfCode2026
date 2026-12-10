from enum import Enum
from typing import List, Tuple, Dict

from days import AOCDay, day

class GridType(Enum):
    WALL = "╳"
    DAMAGE = "."
    VERTICAL = "│"
    HORIZONTAL = "─"
    DOWN_LEFT = "┐"
    DOWN_RIGHT = "┌"
    UP_LEFT = "┘"
    UP_RIGHT = "└"

    def __str__(self):
        return self.value

    @classmethod
    def from_string(cls, string):
        match string:
            case "#":
                return GridType.WALL
            case ".":
                return GridType.DAMAGE
            case "|":
                return GridType.VERTICAL
            case "-":
                return GridType.HORIZONTAL
            case "7":
                return GridType.DOWN_LEFT
            case "F":
                return GridType.DOWN_RIGHT
            case "J":
                return GridType.UP_LEFT
            case "L":
                return GridType.UP_RIGHT
            case _:
                raise ValueError(f"Unknown grid type: {string}")

    def offsets(self) -> List[Tuple[int, int]]:
        match self:
            case GridType.WALL:
                return []
            case GridType.DAMAGE:
                return [(0, -1), (0, 1), (-1, 0), (1, 0)]
            case GridType.VERTICAL:
                return [(0, -1), (0, 1)]
            case GridType.HORIZONTAL:
                return [(-1, 0), (1, 0)]
            case GridType.DOWN_LEFT:
                return [(-1, 0), (0, 1)]
            case GridType.DOWN_RIGHT:
                return [(1, 0), (0, 1)]
            case GridType.UP_LEFT:
                return [(-1, 0), (0, -1)]
            case GridType.UP_RIGHT:
                return [(1, 0), (0, -1)]
            case _:
                raise ValueError(f"Unknown grid type: {self}")

BASE_COSTS = {
    GridType.VERTICAL: 2,
    GridType.HORIZONTAL: 3,
    GridType.DOWN_RIGHT: 5,
    GridType.DOWN_LEFT: 7,
    GridType.UP_RIGHT: 11,
    GridType.UP_LEFT: 13,
    GridType.DAMAGE: 0,
    GridType.WALL: 0,
}

class GridPoint:
    def __init__(self, x, y, value: GridType):
        self.x = x
        self.y = y
        self.value = value
        self.neighbors = []
        for offset in value.offsets():
            self.neighbors.append((x + offset[0], y + offset[1]))

    def cost(self) -> int:
        return BASE_COSTS[self.value] * (1 + self.y + (self.x * 1000))

    def __str__(self):
        return str(self.value)

    def __repr__(self):
        return f"({self.x}, {self.y}, {self.value})"

    def __copy__(self):
        new_p = GridPoint(self.x, self.y, self.value)
        new_p.neighbors = [n for n in self.neighbors]
        return new_p

    def __eq__(self, value: object, /) -> bool:
        return isinstance(value, GridPoint) and self.x == value.x and self.y == value.y and self.value == value.value and self.neighbors == value.neighbors

@day(9)
class Day9(AOCDay):
    print_debug = "c12"
    test_input = """...#..
......
F...F.
L..7..
......
...#..""".split("\n")
    test_input2 = """..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........""".split("\n")

    def debug_grid(self):
        max_x = max(self.grid.keys(), key=lambda x: x[0])[0]
        max_y = max(self.grid.keys(), key=lambda x: x[1])[1]
        for y in range(max_y + 1):
            self.debug("".join(str(self.grid[(x, y)]) for x in range(max_x + 1)))

    def copy_grid(self):
        return {k: v.__copy__() for k, v in self.grid.items()}

    def compare_grid(self, old_grid, new_grid):
        if old_grid.keys() != new_grid.keys():
            return False
        for k, v in old_grid.items():
            if v != new_grid[k]:
                return False
        return True

    def calculate_costs(self):
        return sum(point.cost() for point in self.grid.values())

    def common(self, input_data):
        #input_data = self.test_input2
        self.grid: Dict[Tuple[int, int], GridPoint] = {
            (x, y): GridPoint(x, y, GridType.from_string(c))
            for y, line in enumerate(input_data)
            for x, c in enumerate(line)
        }

    def part1(self, input_data):
        old_grid = {}
        while not self.compare_grid(old_grid, self.grid):
            old_grid = self.copy_grid()
            for point in self.grid:
                # Filter invalid points from the neighbor list
                self.grid[point].neighbors = [q for q in self.grid[point].neighbors if q in self.grid.keys() and point in self.grid[q].neighbors]
                # Check which neighbors we can be sure of that exist
                sure = [q for q in self.grid[point].neighbors if len(self.grid[q].neighbors) == 2]
                if len(sure) == 2:
                    self.grid[point].neighbors = sure
                if len(self.grid[point].neighbors) == 2 or len(sure) == 2:
                    # Set value of this field
                    for option in [GridType.VERTICAL, GridType.HORIZONTAL, GridType.DOWN_LEFT, GridType.DOWN_RIGHT, GridType.UP_LEFT, GridType.UP_RIGHT]:
                        option_offsets = option.offsets()
                        if all((point[0] + option[0], point[1] + option[1]) in self.grid[point].neighbors for option in option_offsets):
                            self.grid[point].value = option
        self.debug_grid()
        yield self.calculate_costs()


    def part2(self, input_data):
        old_grid = {}
        while not self.compare_grid(old_grid, self.grid):
            old_grid = self.copy_grid()
            for point in self.grid:
                # Filter invalid points from the neighbor list
                self.grid[point].neighbors = [q for q in self.grid[point].neighbors if q in self.grid.keys() and point in self.grid[q].neighbors]
                # Check which neighbors we can be sure of that exist
                sure = [q for q in self.grid[point].neighbors if len(self.grid[q].neighbors) == 2]
                if len(sure) == 2:
                    self.grid[point].neighbors = sure
                # If we have 2 neighbors, we know what shape we are.
                if len(self.grid[point].neighbors) == 2:
                    # Set value of this field
                    for option in [GridType.VERTICAL, GridType.HORIZONTAL, GridType.DOWN_LEFT, GridType.DOWN_RIGHT, GridType.UP_LEFT, GridType.UP_RIGHT]:
                        option_offsets = option.offsets()
                        if all((point[0] + option[0], point[1] + option[1]) in self.grid[point].neighbors for option in option_offsets):
                            self.grid[point].value = option

                # If we are only sure about one neighbor, we can find the other one by following the snake and removing
                # the other end from the possible options if it doesn't form one complete loop.
                # (Else we would create multiple loops, which is not allowed.)
                if len(sure) == 1:
                    a, b, size = point, sure[0], 2
                    while len(self.grid[b].neighbors) == 2:
                        a, (b,) = b, [q for q in self.grid[b].neighbors if q != a]
                        size += 1
                    if size < len(self.grid.keys()):
                        self.grid[point].neighbors = [q for q in self.grid[point].neighbors if q != b]

        self.debug_grid()
        yield self.calculate_costs()
