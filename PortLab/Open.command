#!/bin/zsh
set -eu
cd -- "${0:A:h}"
for candidate in .work/trace-env/bin/python .venv/bin/python python3.12 python3; do
  if "$candidate" -B -c 'import sys;sys.exit(sys.version_info<(3,11))' 2>/dev/null; then
    exec "$candidate" -B -X utf8 v8/studio/server.py "$@"
  fi
done
echo "未找到 Python 3.11 或更新版本。请参阅 v8/studio/README.md。" >&2
exit 1
