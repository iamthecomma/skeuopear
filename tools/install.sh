#!/usr/bin/bash
# Skeuopear: install in ONE command (gate G7). Options and what it decides: tools/deploy.py --help.
exec /usr/bin/python3 "$(dirname "$(readlink -f "$0")")/deploy.py" install "$@"
