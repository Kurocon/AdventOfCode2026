from collections import deque, defaultdict
from enum import Enum
from math import inf
from typing import Dict, List, Tuple, Iterable, Optional
import heapq

from days import AOCDay, day


ALL_DIRECTIONS = [(0, -1), (0, 1), (-1, 0), (1, 0)]


class GridType(Enum):
    WALL = "#"
    PATH = "."
    ROBOT = "@"
    SHELTER = "S"

    def __str__(self):
        return self.value

    @classmethod
    def from_string(cls, string):
        match string:
            case "#":
                return GridType.WALL
            case ".":
                return GridType.PATH
            case "@":
                return GridType.ROBOT
            case "S":
                return GridType.SHELTER
            case _:
                raise ValueError(f"Unknown grid type: {string}")

class GridPoint:
    def __init__(self, x, y, value: GridType):
        self.x: int = x
        self.y: int = y
        self.value: GridType = value
        self.neighbors: List[GridPoint] = []

    def neighbor_points(self):
        return [
            (self.x + offset[0], self.y + offset[1])
            for offset in ALL_DIRECTIONS
        ]

    @property
    def coord(self) -> Tuple[int, int]:
        return self.x, self.y

    def __str__(self):
        return str(self.value)

    def __repr__(self):
        return f"({self.x}, {self.y}, {self.value})"


class Grid:
    def __init__(self, grid: Dict[Tuple[int, int], GridPoint]):
        self.grid = grid
        self.build_neighbors()
        self.robots: List[GridPoint] = self.get_robots()
        self.shelters: List[GridPoint] = self.get_shelters()

    def debug(self, debug):
        max_x = max(self.grid.keys(), key=lambda x: x[0])[0]
        max_y = max(self.grid.keys(), key=lambda x: x[1])[1]
        for y in range(max_y + 1):
            debug("".join(str(self.grid[(x, y)]) for x in range(max_x + 1)))

    def debug_distances(self, distances, debug):
        max_x = max(self.grid.keys(), key=lambda x: x[0])[0]
        max_y = max(self.grid.keys(), key=lambda x: x[1])[1]
        for y in range(max_y + 1):
            debug("".join(str(distances.get((x, y), '#'))[-1] for x in range(max_x + 1)))

    def build_neighbors(self):
        for point in self.grid.keys():
            if self.grid[point].value != GridType.WALL:
                for neighbor in self.grid[point].neighbor_points():
                    if self.grid[neighbor].value != GridType.WALL:
                        self.grid[point].neighbors.append(self.grid[neighbor])

    def get_robots(self):
        return [point for point in self.grid.values() if point.value == GridType.ROBOT]

    def get_shelters(self):
        return [point for point in self.grid.values() if point.value == GridType.SHELTER]


@day(10)
class Day10(AOCDay):
    print_debug = ""
    test_input = """###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################""".split("\n")
    grids: List[Grid] = []

    def common(self, input_data):
        #input_data = self.test_input
        cur_grid: Dict[Tuple[int, int], GridPoint] = {}
        self.grids = []
        y = 0
        for line in input_data:
            if line == "":
                self.grids.append(Grid(cur_grid))
                cur_grid = {}
                y = 0
                continue
            for x, c in enumerate(line):
                cur_grid[(x, y)] = GridPoint(x, y, GridType.from_string(c))
            y += 1
        self.grids.append(Grid(cur_grid))

    def dijkstra(self, grid: Dict[Tuple[int, int], GridPoint], source: Tuple[int, int], dest: Tuple[int, int], cost: int = 1):
        assert source in grid.keys()
        dist = {vertex: inf for vertex in grid.keys()}
        previous: dict[Tuple[int, int], Tuple[int, int]] = {vertex: None for vertex in grid.keys()}
        dist[source] = 0
        q: set[Tuple[int, int]] = set(grid.keys())

        while q:
            u: Tuple[int, int] = min(q, key=lambda vertex: dist[vertex])
            q.remove(u)
            if dist[u] == inf or u == dest:
                break
            for v in grid[u].neighbors:
                alt = dist[u] + cost
                if alt < dist[v.coord]:  # Relax (u,v,a)
                    dist[v.coord] = alt
                    previous[v.coord] = u
        s, u = deque(), dest
        while previous[u]:
            s.appendleft(u)
            u = previous[u]
        s.appendleft(u)
        return s

    def part1(self, input_data):
        total_sum = 1
        for grid in self.grids:
            self.debug("==== GRID =====")
            grid.debug(self.debug)
            self.debug("==== PATHS =====")
            path_sum = 0
            for robot in grid.robots:
                for shelter in grid.shelters:
                    path = self.dijkstra(grid.grid, robot.coord, shelter.coord)
                    if len(path) - 1 > 0:
                        self.debug(path)
                        path_sum += len(path) - 1
            self.debug(f"Path sum: {path_sum}")
            total_sum *= path_sum
        yield total_sum

    @staticmethod
    def astar(grid: Dict[Tuple[int, int], GridPoint], source: Iterable[Tuple[int, int]], dest: Iterable[Tuple[int, int]], shelter_distances: Dict[Tuple[int, int], int]) -> Optional[deque[Tuple[int, int]]]:
        def score_of(rs: Iterable[Tuple[int, int]]) -> int:
            return max(shelter_distances[robot] for robot in rs)

        best: Dict[Iterable[Tuple[int, int]], int] = {source: 0}
        q: List[Tuple[int, int, Iterable[Tuple[int, int]]]] = [(score_of(source), 0, source)]
        previous: defaultdict[Iterable[Tuple[int, int]], Iterable[Tuple[int, int]]] = defaultdict(lambda: None)
        while q:
            score, distance, robots = heapq.heappop(q)
            if distance > best[robots]:
                continue
            if all(robot in dest for robot in robots):
                s, u = deque(), dest
                while previous[u]:
                    s.appendleft(u)
                    u = previous[u]
                s.appendleft(u)
                return s

            for direction in ALL_DIRECTIONS:
                # Bump against walls
                new_robots = tuple(
                    (p[0] + direction[0], p[1] + direction[1]) if grid[(p[0] + direction[0], p[1] + direction[1])].value != GridType.WALL else (p[0], p[1])
                    for p in robots
                )
                if distance + 1 < best.get(new_robots, inf):
                    best[new_robots] = distance + 1
                    previous[new_robots] = robots
                    heapq.heappush(q, (distance + 1 + score_of(new_robots), distance + 1, new_robots))
        return None

    def part2(self, input_data):
        total_sum = 1
        for grid in self.grids:
            # Distances to nearest shelters from all points
            shelter_distances = {s.coord: 0 for s in grid.shelters}
            distances_queue = deque(grid.shelters)
            while distances_queue:
                shelter = distances_queue.popleft()
                for p in grid.grid[shelter.coord].neighbors:
                    if p.coord not in shelter_distances:
                        shelter_distances[p.coord] = shelter_distances[shelter.coord] + 1
                        distances_queue.append(p)
            path_sum = 0
            path = self.astar(grid.grid, tuple(x.coord for x in grid.robots), tuple(x.coord for x in grid.shelters), shelter_distances)
            self.debug(f"Path: {path}")
            path_length = len(path) - 1 if path else None
            if path_length:
                path_sum += path_length
            else:
                self.log("Failed to find a path!")
            self.debug(f"Path sum: {path_sum}")
            total_sum *= path_sum
        yield total_sum
