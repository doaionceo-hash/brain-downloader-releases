"""Configure installed host manifests before registering them in Windows."""
import base64
import hashlib
import json
from pathlib import Path
from install_host import FIREFOX_ID, firefox_build

root = Path(__file__).resolve().parent
app = root / "BRAIN-Download"
manifest = json.loads((app / "manifest.json").read_bytes())
digest = hashlib.sha256(base64.b64decode(manifest["key"])).hexdigest()[:32]
extension = "".join(chr(97 + int(c, 16)) for c in digest)
common = dict(name="com.brain.video", description="BRAIN Download", type="stdio", path=str(root / "brain-host.exe"))
for name, allowed in [
    ("native-host", dict(allowed_origins=["chrome-extension://" + extension + "/"])),
    ("firefox-host", dict(allowed_extensions=[FIREFOX_ID])),
]:
    (root / (name + ".json")).write_text(json.dumps({**common, **allowed}), encoding="utf8")
firefox_build(app, root / "BRAIN-Firefox")
