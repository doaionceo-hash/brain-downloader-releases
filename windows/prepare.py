"""Stage the checked release for installation with the isolated Python runtime."""
from pathlib import Path

stage = Path("stage").resolve()
app = stage / "BRAIN-Download"
python = stage / "runtime/python"
pth, = python.glob("python*._pth")
pth.write_text("python312.zip\n.\n../../BRAIN-Download\nimport site\n", encoding="ascii")
(python / "sitecustomize.py").write_text(
    'import os\nfrom pathlib import Path\n'
    'media = Path(__file__).resolve().parent.parent / "media"\n'
    'os.environ["PATH"] = str(media) + os.pathsep + os.environ.get("PATH", "")\n',
    encoding="ascii",
)
for name, script in [("Cai-Bo-Tai", "../configure.py"), ("Tai-HLS", "hls.py"), ("Tai-Nhanh-1-Video", "segmented.py")]:
    (app / (name + ".cmd")).write_text(
        '@echo off\n"%~dp0..\\runtime\\python\\python.exe" -B "%~dp0' + script.replace("/", "\\") + '" %*\n',
        encoding="ascii",
    )
