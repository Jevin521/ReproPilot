#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")"
python3 examples/management_case/analyze.py
python3 examples/management_case/render.py
echo "管理学案例报告已生成在 outputs/management-case.html"
