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
profile = root/"compat"/("macos-appkit" if IS_MACOS else "flutter-umbrella")
headers = {
    "Foundation": [frameworks/"Foundation.framework/Headers/Foundation.h"],
    FLUTTER_FRAMEWORK: [profile/"prelude.h", base/"public-flutter-headers"/ENGINE/FLUTTER_FRAMEWORK/(FLUTTER_FRAMEWORK+".h")],
    "AVFoundation": [frameworks/"CoreGraphics.framework/Headers/CoreGraphics.h", profile/"AVFoundation/AVFoundation.h"] if IS_MACOS else [frameworks/"AVFoundation.framework/Headers/AVFoundation.h"],
}
if IS_MACOS:
    headers["Cocoa"] = [frameworks/"Foundation.framework/Headers/Foundation.h", profile/"AppKit/AppKit.h"]
else:
    headers["UIKit"] = [frameworks/"UIKit.framework/Headers/UIKit.h"]
# Clang builds a module in a separate preprocessor context. The opt-in
# prelude must be imported INSIDE the Flutter module, not just by sources.
# Wrapper headers import actual inputs, never redefine public APIs.
manifest = {}
module_lines = []
for name, paths in headers.items():
    for path in paths:
        assert path.is_file(), path
    wrapper = out/(name+"-survey.h")
    wrapper.write_text("#pragma once\n"+"".join("#import "+json.dumps(str(p))+"\n" for p in paths))
    manifest[name] = {"inputs": [{"header": str(p), "sha256": hashlib.sha256(p.read_bytes()).hexdigest()} for p in paths],
                      "wrapper_sha256": hashlib.sha256(wrapper.read_bytes()).hexdigest()}
    print("Actual explicit module inputs:", name, manifest[name], flush=True)
    module_lines.append("module "+name+" { header "+json.dumps(wrapper.name)+" export * }\n")
(out/"apple-survey.modulemap").write_text("".join(module_lines))
(out/"apple-survey-manifest.json").write_text(json.dumps(manifest,indent=2)+"\n")
