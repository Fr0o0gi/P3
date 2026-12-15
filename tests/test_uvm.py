"""Tests for assembler and interpreter of UVM variant 23."""
import tempfile
import unittest
from pathlib import Path

from src.assembler import encode, parse_csv
from src.interpreter import PROGRAM_BASE, UVM, WORD_MASK


class AssemblerTests(unittest.TestCase):
    """Check machine-code encoding against specification examples."""

    def test_control_sequences(self):
        instructions = [
            {"op": "LOAD", "B": 13, "C": 676},
            {"op": "READ", "B": 28, "C": 807, "D": 16},
            {"op": "WRITE", "B": 468, "C": 18, "D": 3},
            {"op": "NOT", "B": 0, "C": 26},
        ]
        expected = [
            bytes.fromhex("39 8D 54 00 00"),
            bytes.fromhex("31 FC 64 08 00"),
            bytes.fromhex("16 D4 C9 01 00"),
            bytes.fromhex("85 40 03 00 00"),
        ]
        self.assertEqual([encode(item) for item in instructions], expected)

    def test_csv_parser(self):
        self.assertEqual(len(parse_csv("tests/specification.csv")), 4)


class InterpreterTests(unittest.TestCase):
    """Check shared memory and execution of every instruction."""

    def run_program(self, instructions):
        binary = b"".join(encode(item) for item in instructions)
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "program.bin"
            path.write_bytes(binary)
            machine = UVM()
            machine.load_binary(str(path))
        machine.execute()
        return machine

    def test_load_read_write_and_not(self):
        instructions = [
            {"op": "LOAD", "B": 0, "C": 100},
            {"op": "LOAD", "B": 1, "C": 123},
            {"op": "WRITE", "B": 0, "C": 0, "D": 1},
            {"op": "READ", "B": 2, "C": 0, "D": 0},
            {"op": "NOT", "B": 3, "C": 2},
            {"op": "WRITE", "B": 10, "C": 0, "D": 3},
        ]
        machine = self.run_program(instructions)
        self.assertEqual(machine.memory[100], 123)
        self.assertEqual(machine.memory[2], 123)
        self.assertEqual(machine.memory[3], (~123) & WORD_MASK)
        self.assertEqual(machine.memory[110], (~123) & WORD_MASK)
        self.assertNotEqual(machine.memory[PROGRAM_BASE], 0)

    def test_variant_23_vector_result_in_new_vector(self):
        instructions = parse_csv("examples/variant23_task.csv")
        machine = self.run_program(instructions)
        values = list(range(174, 181))
        self.assertEqual(machine.memory[100:107], values)
        self.assertEqual(
            machine.memory[200:207],
            [(~value) & WORD_MASK for value in values],
        )


if __name__ == "__main__":
    unittest.main()
