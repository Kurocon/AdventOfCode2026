from collections import Counter
from functools import cache

from days import AOCDay, day


@day(2)
class Day2(AOCDay):
    print_debug = "2"
    test_input = """""".split("\n")

    WAYPOINTS = "roygbv"

    def test(self, input_data):
        # Part 1 tests
        res = self.part1("obbvb").__next__()
        assert res == 16, f"'obbvb': {res} != 16"
        res = self.part1("roygbv").__next__()
        assert res == 11, f"'roygbv': {res} != 11"
        res = self.part1("vbgyor").__next__()
        assert res == 30, f"'vbgyor': {res} != 30"
        res = self.part1("vvvvvv").__next__()
        assert res == 35, f"'vvvvvv': {res} != 35"

        # Part 2 tests
        res = self.part2("rybryb").__next__()
        assert res == 32, f"'rybryb': {res} != 32"
        res = self.part2("vrvbvg").__next__()
        assert res == 33, f"'vrvbvg': {res} != 33"
        res = self.part2("groovyyoyo").__next__()
        assert res == 55, f"'groovyyoyo': {res} != 55"
        res = self.part2("roygbvroygbvroygbv").__next__()
        assert res == 103, f"'roygbvroygbvroygbv': {res} != 103"

    @cache
    def distance(self, current, target) -> int:
        tgt = self.WAYPOINTS.index(target)
        cur = self.WAYPOINTS.index(current)
        if tgt <= cur:
            tgt += len(self.WAYPOINTS)
        self.debug(f"{current} -> {target} = {tgt}-{cur} = {tgt-cur}")
        return tgt - cur

    def part1(self, input_data):
        cur = "r"
        result = 0
        for c in input_data:
            result += self.distance(cur, c)
            cur = c
        yield result

    def part2(self, input_data):
        new_program = ""
        counts = Counter(input_data)
        for c in "rvbgyo":
            new_program += c*counts[c]
        return self.part1(new_program)
