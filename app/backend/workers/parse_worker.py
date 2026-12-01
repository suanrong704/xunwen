from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from backend.services.parse_office import parse_docx, parse_pptx, parse_xlsx
from backend.services.parse_pdf import parse_pdf
from backend.services.parse_text import parse_csv, parse_markdown, parse_txt
from backend.services.parsed import ParseError, write_parsed

PARSERS = {
    "pdf": parse_pdf,
    "docx": parse_docx,
    "xlsx": parse_xlsx,
    "csv": parse_csv,
    "pptx": parse_pptx,
    "txt": parse_txt,
    "md": parse_markdown,
}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--payload-json", required=True)
    args = parser.parse_args()
    payload = json.loads(args.payload_json)
    extension = str(payload["extension"]).lower()
    parse = PARSERS.get(extension)
    if parse is None:
        result = {
            "ok": False,
            "code": "invalid_file_type",
            "message": "文件类型不受支持。",
        }
        print(json.dumps(result, ensure_ascii=False))
        return 2
    try:
        parsed = parse(Path(payload["source_path"]))
        write_parsed(parsed, Path(payload["output_dir"]), payload["doc_id"])
    except ParseError as exc:
        print(
            json.dumps(
                {"ok": False, "code": exc.code, "message": exc.message},
                ensure_ascii=False,
            )
        )
        return 2
    except Exception as exc:
        print(
            json.dumps(
                {
                    "ok": False,
                    "code": "parse_failed",
                    "message": f"文档解析失败：{exc}",
                },
                ensure_ascii=False,
            )
        )
        return 3
    print(json.dumps({"ok": True}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
