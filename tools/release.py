"""يجهز web/manifest.json بعد أي تغيير في مجلد web.
الاستخدام: python3 tools/release.py   (يزيد رقم النسخة لحاله إذا تغير شي)"""
import hashlib, json, pathlib
web = pathlib.Path(__file__).resolve().parent.parent / "web"
out = web / "manifest.json"
files = {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
         for f in sorted(web.iterdir()) if f.is_file() and f.name != "manifest.json"}
old = json.loads(out.read_text()) if out.exists() else {"version": 0, "files": {}}
if old["files"] != files:
    out.write_text(json.dumps({"version": old["version"] + 1, "minApp": 1, "files": files}, indent=1) + "\n")
print("web version", json.loads(out.read_text())["version"])
