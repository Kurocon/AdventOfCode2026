from itertools import permutations
from math import inf, isqrt
from typing import Generator

from days import AOCDay, day
from collections import deque, defaultdict


class Grid:
    points: dict[tuple[int, int], int]

    def add(self, point: tuple[int, int], value: int) -> None:
        self.points[point] = value

@day(6)
class Day6(AOCDay):
    print_debug = "c12"
    test_input = """7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3""".split("\n")

    def common(self, input_data):
        #input_data = self.test_input
        self.lights_map: dict[int, set[int]] = {}
        for line in input_data:
            line = line.split("-")
            key = int(line[0])
            values = set(map(int, line[1].split(",")))
            if key not in self.lights_map:
                self.lights_map[key] = set()
            self.lights_map[key].update(values)
            for reverse in self.lights_map[key]:
                if reverse not in self.lights_map:
                    self.lights_map[reverse] = set()
                self.lights_map[reverse].add(key)

    def dijkstra(self, source: int, dest: int, cost: int = 1):
        assert source in self.lights_map.keys()
        dist = {vertex: inf for vertex in self.lights_map.keys()}
        previous: dict[int, int] = {vertex: None for vertex in self.lights_map.keys()}
        dist[source] = 0
        q: set[int] = set(self.lights_map.keys())

        while q:
            u: int = min(q, key=lambda vertex: dist[vertex])
            q.remove(u)
            if dist[u] == inf or u == dest:
                break
            for v in self.lights_map[u]:
                alt = dist[u] + cost
                if alt < dist[v]:  # Relax (u,v,a)
                    dist[v] = alt
                    previous[v] = u
        s, u = deque(), dest
        while previous[u]:
            s.appendleft(u)
            u = previous[u]
        s.appendleft(u)
        return s

    def part1(self, input_data):
        corners = set()
        walls = set()
        for k in self.lights_map.keys():
            num_elems = len(self.lights_map[k])
            if num_elems == 2:
                corners.add(k)
            if num_elems == 3:
                walls.add(k)

        # Find paths between all corners
        paths: dict[tuple[int, int], deque[int]] = {}
        max_path_length = (None, 0)
        for corner in corners:
            for other_corner in corners:
                if corner != other_corner:
                    paths[(corner, other_corner)] = self.dijkstra(corner, other_corner)
                    max_path_length = ((corner, other_corner), max(max_path_length[1], len(paths[(corner, other_corner)])))
        self.debug(f"Longest path: {max_path_length}")

        # Find two opposing corner pairs
        opposing_corners = set()
        for corner in corners:
            for other_corner in corners:
                if corner != other_corner and len(paths[(corner, other_corner)]) == max_path_length[1]:
                    opposing_corners.add(tuple(sorted([corner, other_corner])))
        opposing_corners = list(opposing_corners)
        self.debug(f"Opposing corners: {opposing_corners}")

        # Find the centerpoint on each opposing line
        center1_path = paths[(opposing_corners[0][0], opposing_corners[1][0])]
        center1 = center1_path[len(center1_path) // 2]
        center2_path = paths[(opposing_corners[0][1], opposing_corners[1][1])]
        center2 = center2_path[len(center2_path) // 2]
        self.debug(f"Center1: {center1}, Center2: {center2}")

        # Get path between two centers
        path_between_centers = self.dijkstra(center1, center2)
        self.debug(f"Path between centers: {path_between_centers}")
        grid_center = path_between_centers[len(path_between_centers) // 2]

        yield grid_center

    def bfs_distances(self, start, graph: dict[int, set[int]]):
        dist = defaultdict(set)
        dist[0].add(start)
        seen = {start}
        bfs = [(start, 0)]
        for u, d in bfs:
            for v in graph[u]:
                if v not in seen:
                    dist[d + 1].add(v)
                    bfs.append((v, d + 1))
                    seen.add(v)
        # dist[d]: set of nodes that have distance d from start
        return dist

    def manhattan(self, r1, c1, r2, c2):
        return abs(r1 - r2) + abs(c1 - c2)

    def build_coordinate_system(self, corners: tuple[int, int, int, int], distances: dict[int, dict[int, set[int]]], grid_size: int):
        coords = {}
        for i in range(grid_size):
            for j in range(grid_size):
                # Points with correct distance to corner 0 when corner 0 is placed at 0,0
                options = distances[corners[0]][self.manhattan(i, j, 0, 0)]
                # Points with correct distance to corner 1 when corner 1 is placed at 0,n
                options = options.intersection(distances[corners[1]][self.manhattan(i, j, 0, grid_size - 1)])
                # Points with correct distance to corner 2 when corner 2 is placed at n,0
                options = options.intersection(distances[corners[2]][self.manhattan(i, j, grid_size - 1, 0)])
                # Points with correct distance to corner 3 when corner 3 is placed at n,n
                options = options.intersection(distances[corners[3]][self.manhattan(i, j, grid_size - 1, grid_size - 1)])
                if len(options) != 1:
                    return {}
                coords[list(options)[0]] = (i, j)
        return coords

    def part2(self, input_data):
        # Set known initial points
        if len(self.lights_map.keys()) == 9:  # Test input
            known_coords = {1: (11, 20), 2: (10, 22), 3: (12, 20)}
            wanted_point = 7
        else:
            known_coords = {1: (47, 30), 2: (29, 59), 3: (56, 35)}
            wanted_point = 2026

        grid_size = isqrt(len(self.lights_map.keys()))
        corners: set[int] = set(k for k in self.lights_map.keys() if len(self.lights_map[k]) == 2)
        distances: dict[int, dict[int, set[int]]] = {c: self.bfs_distances(c, self.lights_map) for c in corners}

        for rotation in permutations(corners):
            self.debug(f"Rotation: {rotation}")
            # Only consider rotations where the corners are placed correctly
            if rotation[1] not in distances[rotation[0]][grid_size - 1] or rotation[2] not in distances[rotation[0]][grid_size - 1]:
                self.debug(f"Not placed properly")
                continue

            # Build a coordinate system
            coords = self.build_coordinate_system(rotation, distances, grid_size)
            if not coords:
                self.debug(f"Could not build coordinate system")
                continue

            # Check the known coordinates
            x_diffs = {known_coords[k][0] - coords[k][0] for k in known_coords}
            y_diffs = {known_coords[k][1] - coords[k][1] for k in known_coords}
            self.debug(f"x_diffs: {x_diffs}, y_diffs: {y_diffs}")
            if len(x_diffs) != 1 or len(y_diffs) != 1:
                # Not the correct rotation
                self.debug(f"Diffs wrong.")
                continue

            # Get the position of the wanted point
            coords = coords[wanted_point][0] + x_diffs.pop(), coords[wanted_point][1] + y_diffs.pop()
            yield f"ID {wanted_point} is at {coords[0]},{coords[1]}"
            break
