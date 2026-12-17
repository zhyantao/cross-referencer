#!/bin/bash
set -eu
cd "$(dirname "$0")/.."

if [[ ${1:-} == -h || ${1:-} == --help ]]; then
    printf 'Usage: %s [project ...]\nSync selected projects (default: all), then update the OpenGrok index.\n' "$0"
    exit 0
fi

python3 scripts/get-code.py -- "$@"
exec scripts/build-index.sh
