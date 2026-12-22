"""Embed the training package into the single script Kaggle uploads."""

import base64
from io import BytesIO
from pathlib import Path
import re
import zipfile


ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / "run_kaggle.py"
buffer = BytesIO()

with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
    for folder in (ROOT / "code", ROOT / "configs"):
        for path in folder.rglob("*"):
            if path.is_file() and "__pycache__" not in path.parts:
                archive.write(path, path.relative_to(ROOT))
    archive.write(ROOT / "requirements.txt", "requirements.txt")

payload = base64.b64encode(buffer.getvalue()).decode("ascii")
source = SCRIPT.read_text(encoding="utf-8")
source = re.sub(
    r"^SOURCE_ARCHIVE_B64 = .*?$",
    "SOURCE_ARCHIVE_B64 = " + repr(payload),
    source,
    count=1,
    flags=re.MULTILINE,
)
SCRIPT.write_text(source, encoding="utf-8")
print(f"Embedded {len(buffer.getvalue()):,} bytes of project source in {SCRIPT.name}.")
