"""Build explicit empirical module maps from verified prepared public header inputs.

For experimental survey only. These are not Xcode/CocoaPods/SPM module graphs.
"""
import hashlib
import json
import os
import pathlib
from config import ENGINE, FLUTTER_FRAMEWORK, ISIM_VERSION, TARGET_PLATFORM, IS_MACOS, layout

base, _, _ = layout()
sdk = base / f"isim-{ISIM_VERSION}-linux-x86_64" / "sdk"
root = pathlib.Path(os.environ["GITHUB_WORKSPACE"])
frameworks = sdk / "System/Library/Frameworks"
out = root / "module-inputs"
out.mkdir(exist_ok=True)
headers = {
    "Foundation": frameworks/"Foundation.framework/Headers/Foundation.h",
    FLUTTER_FRAMEWORK: base/"public-flutter-headers"/ENGINE/FLUTTER_FRAMEWORK/(FLUTTER_FRAMEWORK+".h"),
    "AVFoundation": root/"compat/macos-appkit/AVFoundation/AVFoundation.h" if IS_MACOS else frameworks/"AVFoundation.framework/Headers/AVFoundation.h",
}
if not IS_MACOS:
    headers["UIKit"] = frameworks/"UIKit.framework/Headers/UIKit.h"
# Only known, actual header files. No module map if a required header is absent.
manifest = {}
for name, path in headers.items():
    assert path.is_file(), path
    manifest[name] = {"header": str(path), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    print("Actual explicit module input:", name, manifest[name], flush=True)
(out/"apple-survey.modulemap").write_text("".join(
    "module "+name+" { header "+json.dumps(str(path))+" export * }\n" for name,path in headers.items()))
(out/"apple-survey-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
