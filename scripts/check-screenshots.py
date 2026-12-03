"""Validate all 40 screenshot and trace pairs against the UI JUnit results."""
import json
import re
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

directory = Path(sys.argv[1])
junit = Path(sys.argv[2])
expected = {f"UI{i:02d}" for i in range(1, 41)}
case_names = {}
for case in ET.parse(junit).getroot().findall(".//testcase"):
    name = case.attrib["name"]
    simple = re.match(r"test_ui(\d{2})_", name)
    param = re.search(r"\[(UI\d{2})-", name)
    case_id = "UI" + simple.group(1) if simple else param.group(1) if param else None
    if case_id is None or case_id in case_names:
        sys.exit(f"Unmapped or duplicate JUnit case: {name}")
    if any(case.find(tag) is not None for tag in ("failure", "error", "skipped")):
        sys.exit(f"Cannot claim successful evidence for {name}")
    case_names[case_id] = name
if set(case_names) != expected:
    sys.exit(f"JUnit coverage mismatch: {expected ^ set(case_names)}")

for folder, extension in (("screenshots", ".png"), ("traces", ".zip")):
    actual = {file.stem for file in (directory / folder).glob("*" + extension)}
    if actual != expected:
        sys.exit(f"{folder} coverage mismatch: {expected ^ actual}")

manifest = []
for case_id in sorted(expected):
    screenshot = directory / "screenshots" / f"{case_id}.png"
    trace = directory / "traces" / f"{case_id}.zip"
    data = screenshot.read_bytes()
    if (len(data) < 1000 or not data.startswith(b"\x89PNG\r\n\x1a\n")
            or data[12:16] != b"IHDR" or data[-8:-4] != b"IEND"):
        sys.exit(f"Invalid PNG: {screenshot}")
    width, height = struct.unpack(">II", data[16:24])
    if width != 1280 or height < 900:
        sys.exit(f"Unexpected PNG dimensions: {screenshot}: {width}x{height}")
    with zipfile.ZipFile(trace) as archive:
        if archive.testzip() is not None or not any(
            name.endswith(".trace") for name in archive.namelist()
        ):
            sys.exit(f"Invalid Playwright trace: {trace}")
    manifest.append({
        "case_id": case_id, "junit_name": case_names[case_id],
        "outcome": "passed", "execution_type": "automated",
        "screenshot": f"screenshots/{case_id}.png",
        "trace": f"traces/{case_id}.zip", "width": width, "height": height,
    })
(directory / "evidence-manifest.json").write_text(
    json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
)
print(f"Verified {len(manifest)} passing browser cases, PNGs and Playwright traces.")
