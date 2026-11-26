from __future__ import annotations

import argparse
import json
from pathlib import Path

from .algorithm import PressRollReleaseService, plan_press_roll_release


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="压榨换辊后的湿部基线与放行处置")
    parser.add_argument("input", nargs="?", type=Path, help="JSON 请求文件")
    parser.add_argument("--batch-id")
    parser.add_argument("--capacity", type=int, default=5)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args(argv)
    if args.input is not None:
        body = json.loads(args.input.read_text(encoding="utf-8"))
    else:
        body = {}
    if args.batch_id:
        body["batch_id"] = args.batch_id
    body.setdefault("capacity", args.capacity)
    result = PressRollReleaseService().run(body) if body.get("batch_id") else plan_press_roll_release(body)
    text = json.dumps(result, ensure_ascii=False, indent=2, default=str)
    if args.output:
        args.output.write_text(text + "\n", encoding="utf-8")
    else:
        print(text)


if __name__ == "__main__":
    main()
