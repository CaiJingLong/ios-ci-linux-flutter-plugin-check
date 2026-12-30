"""Prepare the complete measured public Flutter GN C++ header inputs."""
import hashlib
import json
import pathlib
import runpy
import subprocess

runpy.run_path(str(pathlib.Path(__file__).with_name("prepare-flutter-gn-cxx.py")),run_name="__main__")
root=pathlib.Path("gn-cxx-public")
p=root/"manifest.json"
m=json.loads(p.read_text())
handler=root/"config/__assertion_handler"
subprocess.run(["curl","--fail","--location","--show-error","--retry","2","--max-time","120",
                "https://raw.githubusercontent.com/flutter/flutter/95122026668d749d712dbdb069255e7385e5029f/engine/src/flutter/build/secondary/flutter/third_party/libcxx/config/__assertion_handler",
                "--output",str(handler)],check=True,timeout=180)
data=handler.read_bytes()
blob=hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
assert blob=="e76bd08b6ef8a399f0322e255ac9bf98fe16a134",blob
prior={str(q.relative_to(root)):hashlib.sha256(q.read_bytes()).hexdigest() for q in root.rglob("*") if q.is_file() and q not in (p,handler)}
assert prior==m["files"]
m["files"]["config/__assertion_handler"]=hashlib.sha256(data).hexdigest()
m["assertion_handler_git_blob"]=blob
p.write_text(json.dumps(m,indent=2)+"\n")
print("Complete exact tracked GN config and public header inputs:",len(m["files"]),"files; no runtime or Apple SDK",flush=True)
