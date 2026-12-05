import hashlib
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import shutil
import struct
import subprocess
import sys
import tempfile
import threading
import winreg

root = Path(sys.executable).resolve().parents[2]
media = root / "runtime/media"
with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Edge\NativeMessagingHosts\com.brain.video") as key:
    manifest = json.loads(Path(winreg.QueryValueEx(key, "")[0]).read_bytes())
launcher = Path(manifest["path"])
assert launcher == root / "brain-host.exe" and launcher.is_file()
for tool in ("ffmpeg", "ffprobe", "yt-dlp"):
    assert Path(shutil.which(tool)).resolve() == media / (tool + ".exe")
    subprocess.run([str(media / (tool + ".exe")), "--version" if tool == "yt-dlp" else "-version"], check=True)

def send(job, env):
    message = json.dumps(job).encode()
    raw = subprocess.run([launcher], input=struct.pack("<I",len(message)) + message,
                         stdout=subprocess.PIPE, check=True, timeout=60, env=env).stdout
    assert struct.unpack("<I",raw[:4])[0] == len(raw)-4
    return json.loads(raw[4:])

with tempfile.TemporaryDirectory() as tmp:
    env = dict(os.environ, USERPROFILE=tmp, HOME=tmp, PATH=os.path.join(os.environ["SystemRoot"],"System32"))
    assert send({"action":"ping"},env) == {"ok":True,"version":"3.3.3"}
    os.chdir(tmp)
    sample = Path("fixture.bin")
    sample.write_bytes(bytes(range(256)) * 4096)
    with ThreadingHTTPServer(("127.0.0.1",0),SimpleHTTPRequestHandler) as server:
        threading.Thread(target=server.serve_forever,daemon=True).start()
        try:
            result = send(dict(kind="file",allowed=True,url=f"http://127.0.0.1:{server.server_port}/fixture.bin"),env)
            assert result.get("ok"), result
            assert Path(result["path"]).read_bytes() == sample.read_bytes()
        finally:
            server.shutdown()
    os.chdir(root)
print("PASS installed host registration, bundled tools, native ping and byte-exact file download")
