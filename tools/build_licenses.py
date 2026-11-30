from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from datetime import UTC, datetime
from importlib import metadata
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "app"))

from backend.config import Settings


def canonical_name(name: str) -> str:
    return re.sub(r"[-_.]+", "-", name).casefold()


def load_lock_versions(path: Path) -> dict[str, str]:
    versions = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if "==" not in line:
            continue
        name, version = line.split("==", 1)
        versions[canonical_name(name.strip())] = version.strip()
    return versions


def copyright_lines(text: str) -> str:
    lines = []
    for line in text.splitlines():
        if "copyright" in line.casefold():
            cleaned = " ".join(line.split())
            if cleaned not in lines:
                lines.append(cleaned)
    return "; ".join(lines)


def clean_license_text(text: str) -> str:
    return text.replace("\x00", "").replace("\r\n", "\n")


def pypdfium2_documents() -> list[dict]:
    distribution = metadata.distribution("pypdfium2")
    selected = []
    for relative in distribution.files or []:
        name = str(relative).replace("\\", "/")
        if "/licenses/LICENSES/" not in name and not name.endswith(
            "licenses/BUILD_LICENSES/pdfium.txt"
        ):
            continue
        path = Path(distribution.locate_file(relative))
        selected.append(
            {
                "path": name,
                "text": clean_license_text(
                    path.read_text(encoding="utf-8", errors="replace")
                ),
            }
        )
    return sorted(selected, key=lambda item: item["path"])


def load_python_packages(dump_path: Path, lock_versions: dict[str, str]):
    dump = json.loads(dump_path.read_text(encoding="utf-8"))
    packages = []
    for item in dump:
        name = item["Name"]
        license_text = clean_license_text(
            (item.get("LicenseText") or "").strip()
        )
        documents = []
        notice = ""
        if name.casefold() == "pypdfium2":
            documents = pypdfium2_documents()
            license_text = "See license_documents for bundled PDFium notices."
            notice = (
                "Includes PDFium and bundled build dependency notices; "
                "see license_documents."
            )
        elif not license_text:
            notice = "Installed package metadata did not include a license text."
        expected_version = lock_versions.get(canonical_name(name))
        packages.append(
            {
                "name": name,
                "version": item["Version"],
                "license": item.get("License") or "UNKNOWN",
                "source_url": item.get("URL") or "",
                "license_url": item.get("URL") or "",
                "copyright": copyright_lines(license_text),
                "modified": False,
                "notice": notice,
                "license_text": license_text,
                "license_documents": documents,
                "version_matches_lock": expected_version == item["Version"],
            }
        )
    return packages


def load_vendor_packages(manifest_path: Path):
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    packages = []
    for item in manifest["packages"]:
        license_path = ROOT / item["files"][1]["path"]
        license_text = clean_license_text(
            license_path.read_text(encoding="utf-8")
        )
        packages.append(
            {
                "name": item["name"],
                "version": item["version"],
                "license": item["license"],
                "source_url": item["source_url"],
                "license_url": item["source_url"],
                "copyright": copyright_lines(license_text),
                "modified": False,
                "notice": "",
                "license_text": license_text,
                "license_documents": [],
                "version_matches_lock": True,
                "files": item["files"],
            }
        )
    return packages


def build_notices(project, packages) -> str:
    lines = [
        "# Third-Party Notices",
        "",
        "循文 uses the following third-party components. This file is generated",
        "from the locked Python environment and the vendored frontend manifest.",
        "",
        "## Component Summary",
        "",
        "| Component | Version | License | Source |",
        "|---|---|---|---|",
    ]
    for package in sorted(packages, key=lambda item: item["name"].casefold()):
        lines.append(
            f"| {package['name']} | {package['version']} | "
            f"{package['license']} | {package['source_url']} |"
        )
    lines.extend(["", "## License Texts", ""])
    for package in sorted(packages, key=lambda item: item["name"].casefold()):
        lines.extend(
            [
                f"### {package['name']} {package['version']}",
                "",
                f"- License: {package['license']}",
                f"- Source: {package['source_url']}",
                f"- Modified: {'yes' if package['modified'] else 'no'}",
            ]
        )
        if package["notice"]:
            lines.append(f"- Notice: {package['notice']}")
        lines.extend(["", "```text", package["license_text"] or "UNKNOWN", "```", ""])
        for document in package["license_documents"]:
            lines.extend(
                [
                    f"#### {document['path']}",
                    "",
                    "```text",
                    document["text"],
                    "```",
                    "",
                ]
            )
    return "\n".join(lines).rstrip() + "\n"


def ensure_license_dump(path: Path) -> None:
    if path.exists():
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            sys.executable,
            "-m",
            "piplicenses",
            "--format=json",
            "--with-urls",
            "--with-license-file",
            "--output-file",
            str(path),
        ],
        check=True,
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--dump",
        type=Path,
        default=ROOT / "tmp" / "license_dump.json",
    )
    parser.add_argument(
        "--vendor-manifest",
        type=Path,
        default=ROOT / "web" / "vendor" / "manifest.json",
    )
    parser.add_argument(
        "--output-json",
        type=Path,
        default=ROOT / "web" / "licenses.json",
    )
    parser.add_argument(
        "--output-notices",
        type=Path,
        default=ROOT / "THIRD_PARTY_NOTICES.md",
    )
    args = parser.parse_args()

    ensure_license_dump(args.dump)
    settings = Settings.load()
    if not settings.project_source_url.startswith(("http://", "https://")):
        raise ValueError("OPC_PROJECT_SOURCE_URL must be an HTTP(S) URL")

    lock_versions = load_lock_versions(ROOT / "requirements.lock.txt")
    packages = load_python_packages(args.dump, lock_versions)
    packages.extend(load_vendor_packages(args.vendor_manifest))
    packages.sort(key=lambda item: item["name"].casefold())

    project = {
        "name": "循文",
        "version": "0.1.0",
        "license": "Apache-2.0",
        "source_url": settings.project_source_url,
        "notice_url": "/LICENSE",
    }
    generated_at = datetime.now(UTC).replace(microsecond=0).isoformat().replace(
        "+00:00",
        "Z",
    )
    result = {
        "project": project,
        "packages": packages,
        "generated_at": generated_at,
    }
    args.output_json.parent.mkdir(parents=True, exist_ok=True)
    args.output_json.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    args.output_notices.write_text(
        build_notices(project, packages),
        encoding="utf-8",
    )
    print(
        f"generated {args.output_json} and {args.output_notices}; "
        f"packages={len(packages)}"
    )


if __name__ == "__main__":
    main()
