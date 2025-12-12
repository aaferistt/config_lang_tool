import argparse
import json
import sys

from .errors import ConfigToolError
from .parser import parse_config


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Вариант 2: учебный язык -> JSON (в файл)")
    ap.add_argument("--input", "-i", required=True, help="Путь к входному файлу")
    ap.add_argument("--output", "-o", required=True, help="Путь к выходному JSON файлу")
    args = ap.parse_args(argv)

    try:
        with open(args.input, "r", encoding="utf-8") as f:
            text = f.read()

        data = parse_config(text)

        with open(args.output, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return 0

    except FileNotFoundError as e:
        print(f"Файл не найден: {e.filename}", file=sys.stderr)
        return 2
    except ConfigToolError as e:
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
