#!/bin/bash
set -e

echo "=== Контрольные последовательности ==="
python3 -m src.assembler -s tests/specification.csv -o specification.bin -t
python3 -m src.interpreter -b specification.bin -d specification.json --start 0 --end 40

echo "=== Задача варианта 23 ==="
python3 -m src.assembler -s examples/variant23_task.csv -o variant23.bin
python3 -m src.interpreter -b variant23.bin -d variant23.json --start 100 --end 206
cat variant23.json

echo "=== Тесты ==="
python3 -m unittest discover -s tests -v
