#!/bin/bash
set -e

echo "=== Контрольные последовательности ==="
python3 -m src.assembler -s tests/specification.csv -o specification.bin -t
python3 -m src.interpreter -b specification.bin -d specification.json --start 0 --end 40

echo "=== Задача варианта 23 ==="
python3 -m src.assembler -s examples/variant23_task.csv -o variant23.bin
python3 -m src.interpreter -b variant23.bin -d variant23.json --start 100 --end 206
cat variant23.json

echo "=== Копирование массива ==="
python3 -m src.assembler -s examples/memory_copy.csv -o memory_copy.bin
python3 -m src.interpreter -b memory_copy.bin -d memory_copy.json --start 100 --end 103
cat memory_copy.json

echo "=== Побитовое НЕ числа 180 ==="
python3 -m src.assembler -s examples/not_register.csv -o not_register.bin
python3 -m src.interpreter -b not_register.bin -d not_register.json --start 1 --end 2
cat not_register.json

echo "=== Тесты ==="
python3 -m unittest discover -s tests -v
