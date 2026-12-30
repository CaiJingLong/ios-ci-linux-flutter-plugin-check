"""Acquire exact published public source archive, no dependency installation or code execution."""
import hashlib
import io
import json
import pathlib
import shutil
import tarfile
import urllib.request
URL = "https://pub.dev/api/archives/sqflite_darwin-2.4.6.tar.gz"
EXPECTED = "6ef57df819b502e306d0b58ba6cb614952d294b825c003feba3c47764c20a825"
with urllib.request.urlopen(URL,timeout=60) as response:
    data=response.read()
actual=hashlib.sha256(data).hexdigest()
assert actual==EXPECTED,(actual,EXPECTED)
root=pathlib.Path("upstream/sqflite_darwin").resolve()
root.mkdir(parents=True)
with tarfile.open(fileobj=io.BytesIO(data),mode="r:gz") as archive:
    for item in archive.getmembers():
        path=pathlib.PurePosixPath(item.name)
        if not path.parts or not (path.parts[0]=="darwin" or item.name in ("LICENSE","pubspec.yaml")):
            continue
        if path.is_absolute() or ".." in path.parts or not (item.isdir() or item.isfile()):
            raise ValueError("Unexpected archive member: "+item.name)
        target=root.joinpath(*path.parts)
        if item.isdir():
            target.mkdir(parents=True,exist_ok=True)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            with archive.extractfile(item) as src, target.open("wb") as dst:
                shutil.copyfileobj(src,dst)
pathlib.Path("survey-reports").mkdir(exist_ok=True)
pathlib.Path("survey-reports/sqflite-source.json").write_text(json.dumps(
    {"package":"sqflite_darwin","version":"2.4.6","url":URL,"archive_sha256":actual}, indent=2)+"\n")
print("Verified unmodified public sqflite_darwin 2.4.6 archive SHA256",actual,flush=True)
