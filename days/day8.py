import math

from days import AOCDay, day


@day(8)
class Day8(AOCDay):
    print_debug = ""
    test_input = """Seed: abcde
Password start: 60
Password length: 8""".split("\n")

    def common(self, input_data):
        #input_data = self.test_input
        for line in input_data:
            parts = line.split(": ")
            if parts[0] == "Seed":
                self.seed = parts[1]
            elif parts[0] == "Password start":
                self.start = int(parts[1])
            elif parts[0] == "Password length":
                self.length = int(parts[1])

    def naive_hash_string(self):
        string = self.seed
        i = 0
        while len(string) < (self.start + self.length):
            i += 1
            self.debug(string)
            string += "".join(reversed(string[(i-1):(i-1+i)]))
        return string

    def part1(self, input_data):
        hash_string = self.naive_hash_string()
        yield hash_string[self.start - 1:(self.start + self.length - 1)]

    def convert_index(self, i: int):
        # Fancy triangular numbers math
        i -= len(self.seed)
        n = math.ceil((math.sqrt(1 + 8 * i) - 1) / 2)
        row_pos = i - (((n - 1) * n) // 2)
        res = n + n - row_pos
        return res

    def part2(self, input_data):
        self.start += 100000000000000
        out = ""
        for i in range(self.start, self.start + self.length):
            while i > len(self.seed):
                i = self.convert_index(i)
            out += self.seed[i - 1]
        yield out
