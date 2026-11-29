#!/usr/bin/env bash
# Примеры запуска из корня проекта после python -m pip install -e .
weather --help
weather -i data/input.txt -m process --min-mm 10 -o data/output.txt
weather -i data/pressure.txt -m process --reference 1000 -v
weather -i data/temperature.txt -m analyze --to-fahrenheit
weather -i data/input.txt -m stats
