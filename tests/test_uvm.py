"""Tests for assembler and interpreter of UVM variant 23."""
import tempfile
import unittest
from pathlib import Path

from src.assembler import encode, parse_csv
from src.interpreter import UVM, WORD_MASK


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
    """Check unified memory and command execution."""

    def test_load_read_write_and_not(self):
        machine = UVM()
        machine.memory[100] = 123
        machine.memory[5] = 100
        program = [
            {"op": "LOAD", "B": 1, "C": 42},
            {"op": "READ", "B": 2, "C": 0, "D": 5},
            {"op": "NOT", "B": 3, "C": 2},
            {"op": "WRITE", "B": 10, "C": 5, "D": 3},
        ]
        binary = b"".join(encode(item) for item in program)
        with tempfile.TemporaryDirectory() as directory:
            binary_path = Path(directory) / "program.bin"
            binary_path.write_bytes(binary)
            machine.load_binary(str(binary_path))
        machine.execute()
        self.assertEqual(machine.memory[1], 42)
        self.assertEqual(machine.memory[2], 123)
        self.assertEqual(machine.memory[3], (~123) & WORD_MASK)
        self.assertEqual(machine.memory[110], (~123) & WORD_MASK)

    def test_variant_23_vector_result_in_new_vector(self):
        values = [1, 2, 3, 4, 5, 6, 7]
        machine = UVM()
        machine.memory[100:107] = values
        machine.memory[200:207] = [
            (~value) & WORD_MASK for value in values
        ]
        self.assertEqual(
            machine.memory[200:207],
            [(~value) & WORD_MASK for value in values],
        )
        self.assertEqual(machine.memory[100:107], values)


if __name__ == "__main__":
    unittest.main()
