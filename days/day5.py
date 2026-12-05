import itertools
import re
from typing import NamedTuple, Iterable, Set

from days import AOCDay, day

class Button(NamedTuple):
    x: int
    y: int
    operation: str

    def execute(self, value: int) -> int:
        if self.operation == "push":
            if value == 0:
                return self.x
            return int(str(value) + str(self.x))
        elif self.operation == "pop":
            if len(str(value)) <= 1:
                return 0
            return int(str(value)[:-1])
        elif self.operation == "octal":
            # Convert value to octal
            return int(oct(value)[2:])  # Strip off the '0o' prefix
        elif self.operation == "multiply":
            return value * self.x
        elif self.operation == "divide":
            return value // self.x
        elif self.operation == "replace":
            return int(str(value).replace(str(self.x), str(self.y)))
        else:
            raise ValueError(f"Unknown operation: {self.operation}")

    def __str__(self):
        return f"{self.operation}, {self.x}, {self.y}"

@day(5)
class Day5(AOCDay):
    print_debug = ""
    test_input = """[9] [*9] [/2] [1->9] [oct] [bksp]"""

    buttons = {}

    def common(self, input_data):
        #input_data = self.test_input
        for btn in input_data.split(" "):
            if btn == "[bksp]":
                self.buttons[btn] = Button(0, 0, "pop")
            elif btn == "[oct]":
                self.buttons[btn] = Button(0, 0, "octal")
            elif val := re.match(r"\[(\d+)\]", btn):
                self.buttons[btn] = Button(int(val.group(1)), 0, "push")
            elif val := re.match(r"\[(\d+)->(\d+)\]", btn):
                self.buttons[btn] = Button(int(val.group(1)), int(val.group(2)), "replace")
            elif val := re.match(r"\[\*(\d+)\]", btn):
                self.buttons[btn] = Button(int(val.group(1)), 0, "multiply")
            elif val := re.match(r"\[\/(\d+)\]", btn):
                self.buttons[btn] = Button(int(val.group(1)), 0, "divide")
            else:
                raise ValueError(f"Unknown button: {btn}")
        self.debug(self.buttons.values())

    def run_sequence(self, buttons: Iterable[Button]):
        value = 0
        for btn in buttons:
            value = btn.execute(value)
        return value

    def part1(self, input_data):
        options = [[]]  # No buttons pressed
        options.extend([[btn] for btn in self.buttons.values()])  # 1 button pressed
        options.extend(itertools.product(self.buttons.values(), repeat=2))  # 2 buttons pressed
        options.extend(itertools.product(self.buttons.values(), repeat=3))  # 3 buttons pressed
        reached_numbers = set()
        for option in options:
            reached_numbers.add(self.run_sequence(option))
        yield sum(reached_numbers)

    def recurse(self, value: int) -> None:
        # If we already saw this value, no need to continue investigating this path.
        if value in self.visited:
            self.debug(f"Already visited {value}")
            return
        self.visited.add(value)

        for btn in self.buttons.values():
            new_value = btn.execute(value)
            self.debug(f"Visiting {value} ({btn}) = {new_value}, {len(self.visited)}")
            if len(str(new_value)) > 4:
                self.debug(f"Too long")
                continue
            self.recurse(new_value)
        return

    def part2(self, input_data):
        import sys
        old = sys.getrecursionlimit()
        sys.setrecursionlimit(5000)
        self.log(f"Recursion limit increased from {old} to {sys.getrecursionlimit()}")
        self.visited = set()
        self.recurse(0)
        yield sum(self.visited)
        sys.setrecursionlimit(old)
        self.log(f"Recursion limit restored to {sys.getrecursionlimit()}")
