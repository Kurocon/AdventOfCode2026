from days import AOCDay, day
from typing import NamedTuple


class Point(NamedTuple):
    x: int
    y: int


@day(3)
class Day3(AOCDay):
    print_debug = None
    test_input = """#######
#######
#######
#######
#######
#######
#######""".split("\n")

    grid = {}
    width = 0
    height = 0
    seen = set()

    def detect(self, point: Point):
        squares = 0
        for n in range(1, self.width - point.x):
            # Get squares with this offset
            square = [
                point,  # top lefst
                Point(x=point.x + n, y=point.y),  # top right
                Point(x=point.x, y=point.y + n),  # bottom left
                Point(x=point.x + n, y=point.y + n),  # bottom right
            ]
            try:
                for p in square:
                    self.grid[p]
                if all(self.grid[p] for p in square[1:]):
                    s_h = (
                        (square[0].x, square[0].y),
                        (square[1].x, square[1].y),
                        (square[2].x, square[2].y),
                        (square[3].x, square[3].y),
                    )
                    s_h = tuple(sorted(s_h))
                    if s_h not in self.seen:
                        squares += 1
                        self.seen.add(s_h)
            except KeyError:
                pass
        return squares

    def detect2(self, point: Point):
        squares = 0
        for n in range(1, self.width - point.x):
            for xoffset in range(0, self.width - point.x - 1):
                for yoffset in range(0 - point.y, self.height - point.y - 1):
                    # Get squares with this offset
                    square = [
                        point,  # top left
                        Point(x=point.x + n + xoffset, y=point.y + yoffset),  # top right
                        Point(x=point.x - yoffset, y=point.y + n + xoffset),  # bottom left
                        Point(x=point.x + n - yoffset + xoffset, y=point.y + n + xoffset + yoffset),  # bottom right
                    ]
                    try:
                        for p in square:
                            self.grid[p]
                        if all(self.grid[p] for p in square[1:]):
                            s_h = (
                                (square[0].x, square[0].y),
                                (square[1].x, square[1].y),
                                (square[2].x, square[2].y),
                                (square[3].x, square[3].y),
                            )
                            s_h = tuple(sorted(s_h))
                            if s_h not in self.seen:
                                squares += 1
                                self.seen.add(s_h)
                    except KeyError:
                        pass
        return squares

    def common(self, input_data):
        self.grid = {}
        self.width = len(input_data[0])
        self.height = len(input_data)
        self.seen = set()
        # Parse grid
        for y in range(self.height):
            for x in range(self.width):
                self.grid[Point(x=x, y=y)] = input_data[y][x] == "#"

    def part1(self, input_data):
        # Detect squares
        all_squares = 0
        for y in range(self.height):
            for x in range(self.width):
                point = Point(x=x, y=y)
                if self.grid[point]:
                    # Tree found, detect from here
                    self.debug(f"{point} of {(self.width, self.height)}")
                    all_squares += self.detect(point)
        yield all_squares

    def part2(self, input_data):
        # Detect squares
        all_squares = 0
        for y in range(self.height):
            for x in range(self.width):
                point = Point(x=x, y=y)
                if self.grid[point]:
                    # Tree found, detect from here
                    self.debug(f"{point} of {(self.width, self.height)}")
                    all_squares += self.detect2(point)
        yield all_squares
