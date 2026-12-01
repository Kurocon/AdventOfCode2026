from days import AOCDay, day
from collections import Counter


@day(1)
class Day1(AOCDay):
    print_debug = "c12"
    test_input = """57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76""".split("\n")

    def common(self, input_data):
        self.counts = Counter(input_data)
        self.most_common = self.counts.most_common()

    def part1(self, input_data):
        most = self.most_common[:3]
        yield int(most[0][0]) * int(most[1][0]) * int(most[2][0])

    def part2(self, input_data):
        least = self.most_common[-3:]
        yield int(least[0][0]) * int(least[1][0]) * int(least[2][0])
