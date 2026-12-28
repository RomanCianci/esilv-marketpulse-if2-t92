#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
exec python -m src.app.dashboard
