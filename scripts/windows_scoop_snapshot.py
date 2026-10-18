import subprocess
from pathlib import Path

project_root = Path(__file__).parent.parent
output = project_root / "backup" / "windows-scoop-list.txt"
output.parent.mkdir(parents=True, exist_ok=True)

result = subprocess.run(
    ["powershell.exe", "-NoProfile", "-Command", "scoop list"],
    capture_output=True,
    text=True,
    check=True,
)

output.write_text(result.stdout, encoding="utf-8")

print(f"Scoop snapshot saved: {output}")
