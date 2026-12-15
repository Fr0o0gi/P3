"""CSV assembler for UVM variant 23."""
import argparse
import csv
import sys
from pathlib import Path

OPCODES = {"LOAD": 57, "READ": 49, "WRITE": 22, "NOT": 133}
COMMAND_SIZE = 5
FIELD_LIMITS = {
    "LOAD": {"B": 0x1F, "C": 0x7FFFF},
    "READ": {"B": 0x1F, "C": 0x3FF, "D": 0x1F},
    "WRITE": {"B": 0x3FF, "C": 0x1F, "D": 0x1F},
    "NOT": {"B": 0x1F, "C": 0x1F},
}


def parse_csv(source: str) -> list[dict[str, int | str]]:
    """Parse CSV source into validated instruction dictionaries."""
    path = Path(source)
    if not path.is_file():
        raise FileNotFoundError(f"Source file does not exist: {source}")
    instructions = []
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream)
        if not reader.fieldnames or "op" not in reader.fieldnames:
            raise ValueError("CSV header must contain the 'op' column")
        for line_number, row in enumerate(reader, start=2):
            operation = (row.get("op") or "").strip().upper()
            if operation not in OPCODES:
                raise ValueError(f"Line {line_number}: unknown operation")
            instruction = {"op": operation}
            for field, maximum in FIELD_LIMITS[operation].items():
                raw_value = row.get(field)
                if raw_value is None or not raw_value.strip():
                    raise ValueError(
                        f"Line {line_number}: field {field} is required"
                    )
                value = int(raw_value)
                if not 0 <= value <= maximum:
                    raise ValueError(
                        f"Line {line_number}: {field} must be in "
                        f"range 0..{maximum}"
                    )
                instruction[field] = value
            instructions.append(instruction)
    return instructions


def encode(instruction: dict[str, int | str]) -> bytes:
    """Encode one instruction as a five-byte little-endian word."""
    operation = str(instruction["op"]).upper()
    if operation not in OPCODES:
        raise ValueError(f"Unknown operation: {operation}")
    word = OPCODES[operation]
    if operation == "LOAD":
        word |= int(instruction["B"]) << 8
        word |= int(instruction["C"]) << 13
    elif operation == "READ":
        word |= int(instruction["B"]) << 8
        word |= int(instruction["C"]) << 13
        word |= int(instruction["D"]) << 23
    elif operation == "WRITE":
        word |= int(instruction["B"]) << 8
        word |= int(instruction["C"]) << 18
        word |= int(instruction["D"]) << 23
    else:
        word |= int(instruction["B"]) << 8
        word |= int(instruction["C"]) << 13
    return word.to_bytes(COMMAND_SIZE, byteorder="little")


def assemble(source: str, output: str, test_mode: bool = False) -> int:
    """Assemble a CSV program and write its binary representation."""
    instructions = parse_csv(source)
    binary = b"".join(encode(item) for item in instructions)
    Path(output).write_bytes(binary)
    if test_mode:
        for index, instruction in enumerate(instructions, start=1):
            print(f"Command {index}: {instruction}")
        print("Bytes:", " ".join(f"{byte:02X}" for byte in binary))
    print(f"Commands: {len(instructions)}")
    print(f"Binary size: {len(binary)} bytes")
    return len(instructions)


def main() -> None:
    """Run the assembler command-line interface."""
    parser = argparse.ArgumentParser(description="UVM variant 23 assembler")
    parser.add_argument("-s", "--source", required=True)
    parser.add_argument("-o", "--output", required=True)
    parser.add_argument("-t", "--test", action="store_true")
    args = parser.parse_args()
    try:
        assemble(args.source, args.output, args.test)
    except (OSError, ValueError, KeyError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
