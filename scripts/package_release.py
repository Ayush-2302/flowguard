"""Build and package the local FlowGuard demo without private workspace data."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import zipfile


ROOT = Path(__file__).resolve().parents[1]
UI = ROOT / "ui"
BACKEND = ROOT / "backend"
ARCHIVE = ROOT / "dist" / "flowguard-demo.zip"


def main():
    npm = shutil.which("npm.cmd" if os.name == "nt" else "npm")
    if npm is None:
        raise SystemExit("Install Node.js and npm before packaging.")

    # Build the same-origin demo using public configuration only.
    env = os.environ.copy()
    env.update(VITE_API_URL="", VITE_BACKEND_API_URL="", VITE_FLOWGUARD_TOKEN="local-demo-token-change-me")
    with tempfile.TemporaryDirectory(prefix="flowguard-build-") as directory:
        output = Path(directory) / "web"
        subprocess.run(
            [npm, "run", "build", "--", "--outDir", str(output)],
            cwd=UI, env=env, check=True,
        )
        ARCHIVE.parent.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(ARCHIVE, "w", zipfile.ZIP_DEFLATED) as archive:
            for file in sorted((BACKEND / "app").rglob("*.py")):
                archive.write(file, file.relative_to(BACKEND).as_posix())
            archive.write(BACKEND / "requirements-local.txt", "requirements.txt")
            archive.write(ROOT / "docs" / "runnable-release.md", "README.md")
            archive.write(ROOT / "docs" / "sample-policy.txt", "sample-policy.txt")
            dashboard_files = [output / "index.html", output / "favicon.svg"]
            dashboard_files.extend(sorted((output / "assets").rglob("*")))
            for file in dashboard_files:
                if file.is_file():
                    archive.write(file, f"app/web/{file.relative_to(output).as_posix()}")
    print(f"Created {ARCHIVE}")


if __name__ == "__main__":
    main()
