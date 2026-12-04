from days import AOCDay, day


@day(4)
class Day4(AOCDay):
    print_debug = ""
    test_input = """rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???""".split("\n")

    def part1(self, input_data):
        total_instructions = 0
        for line in input_data:
            total_instructions += self.solve_line(line)
        yield total_instructions

    def part2(self, input_data):
        full_input = "".join(input_data)
        yield self.solve_line(full_input)

    def solve_line(self, line: str) -> int:
        for possible_length in range(1, len(line)):
            if self.solveable_for(line, possible_length):
                return possible_length
        return len(line)

    def solveable_for(self, line, substring_length):
        substrings = [line[i:i+substring_length] for i in range(0, len(line), substring_length)]
        self.debug(f"{substring_length}, {substrings}")
        for i in range(substring_length):
            substring_chars_at_pos = set(substring[i] for substring in substrings if len(substring) > i)
            try:
                substring_chars_at_pos.remove('?')
            except KeyError:
                pass
            if len(substring_chars_at_pos) <= 1:
                continue
            return False
        return True
