"""Interpreter for UVM variant 23."""
import argparse
import json
import sys
from pathlib import Path

MEMORY_SIZE = 4096
COMMAND_SIZE = 5
PROGRAM_BASE = 2048
WORD_MASK = 0xFFFFFFFF
OPCODE_LOAD = 57
OPCODE_READ = 49
OPCODE_WRITE = 22
OPCODE_NOT = 133


class UVM:
    """Virtual machine with one shared command and data memory."""

    def __init__(self, memory_size: int = MEMORY_SIZE) -> None:
        """Create unified memory and initialize the program counter."""
        self.memory = [0] * memory_size
        self.program_start = PROGRAM_BASE
        self.program_size = 0

    def load_binary(self, binary_path: str) -> None:
        """Load five-byte instructions into the code area of shared memory."""
        data = Path(binary_path).read_bytes()
        if len(data) % COMMAND_SIZE:
            raise ValueError("Binary size must be divisible by five")
        words = [
            int.from_bytes(data[offset:offset + COMMAND_SIZE], "little")
            for offset in range(0, len(data), COMMAND_SIZE)
        ]
        end = self.program_start + len(words)
        if end > len(self.memory):
            raise ValueError("Program does not fit in virtual memory")
        self.memory[self.program_start:end] = words
        self.program_size = len(words)

    @staticmethod
    def decode(word: int) -> dict[str, int]:
        """Decode a 40-bit instruction into its operation and fields."""
        operation = word & 0xFF
        fields = {"A": operation}
        if operation == OPCODE_LOAD:
            fields["B"] = (word >> 8) & 0x1F
            fields["C"] = (word >> 13) & 0x7FFFF
        elif operation == OPCODE_READ:
            fields["B"] = (word >> 8) & 0x1F
            fields["C"] = (word >> 13) & 0x3FF
            fields["D"] = (word >> 23) & 0x1F
        elif operation == OPCODE_WRITE:
            fields["B"] = (word >> 8) & 0x3FF
            fields["C"] = (word >> 18) & 0x1F
            fields["D"] = (word >> 23) & 0x1F
        elif operation == OPCODE_NOT:
            fields["B"] = (word >> 8) & 0x1F
            fields["C"] = (word >> 13) & 0x1F
        else:
            raise ValueError(f"Unknown opcode: {operation}")
        return fields

    def _check_address(self, address: int) -> None:
        """Ensure that a data address belongs to virtual memory."""
        if not 0 <= address < len(self.memory):
            raise IndexError(f"Memory address out of range: {address}")

    def execute(self) -> None:
        """Run instructions stored in the shared memory array."""
        pc = self.program_start
        end = pc + self.program_size
        while pc < end:
            instruction = self.decode(self.memory[pc])
            operation = instruction["A"]
            if operation == OPCODE_LOAD:
                self.memory[instruction["B"]] = instruction["C"]
            elif operation == OPCODE_READ:
                base = self.memory[instruction["D"]]
                address = base + instruction["C"]
                self._check_address(address)
                self.memory[instruction["B"]] = self.memory[address]
            elif operation == OPCODE_WRITE:
                base = self.memory[instruction["C"]]
                address = base + instruction["B"]
                self._check_address(address)
                self.memory[address] = self.memory[instruction["D"]]
            else:
                value = self.memory[instruction["C"]]
                self.memory[instruction["B"]] = (~value) & WORD_MASK
            pc += 1

    def dump_memory(self, output: str, start: int, end: int) -> None:
        """Write an inclusive memory range to a JSON file."""
        if start < 0 or end < start or end >= len(self.memory):
            raise ValueError("Invalid memory dump range")
        result = {str(address): self.memory[address]
                  for address in range(start, end + 1)}
        Path(output).write_text(
            json.dumps(result, indent=2), encoding="utf-8"
        )


def main() -> None:
    """Run the interpreter command-line interface."""
    parser = argparse.ArgumentParser(description="UVM variant 23 interpreter")
    parser.add_argument("-b", "--binary", required=True)
    parser.add_argument("-d", "--dump", required=True)
    parser.add_argument("--start", type=int, required=True)
    parser.add_argument("--end", type=int, required=True)
    args = parser.parse_args()
    try:
        machine = UVM()
        machine.load_binary(args.binary)
        machine.execute()
        machine.dump_memory(args.dump, args.start, args.end)
    except (OSError, ValueError, IndexError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
