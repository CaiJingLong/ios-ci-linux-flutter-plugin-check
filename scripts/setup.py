"""Download only fixed, hash-verified packages and public Flutter declarations."""
import concurrent.futures
import hashlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import tempfile
from config import (CLANG_REV, COMMON_HEADERS, ENGINE, IOS_HEADERS, ISIM_SHA,
                    ISIM_VERSION, TARGET, TARGET_PLATFORM, TARGET_MACROS, IS_MACOS, DEPLOYMENT_TARGET, TARGET_ARCH, IS_INTEL, TARGET_ENVIRONMENT, IS_SIMULATOR, IS_GN_CXX,
                    MACOS_SHARED_FRAMEWORKS, MACOS_HEADERS, FLUTTER_FRAMEWORK,
                    layout, workspace_path)

def run(argv, timeout=320):
    subprocess.run(argv, check=True, timeout=timeout)

def download(url, path):
    print("Downloading", url, flush=True)
    run(["curl", "--fail", "--location", "--show-error", "--retry", "2",
         "--connect-timeout", "20", "--max-time", "240", "--output", str(path), url], 760)

def sha256(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()

def require_digest(path, digest):
    actual = sha256(path)
    if actual != digest:
        raise ValueError(f"SHA-256 mismatch: {path.name}: {actual}")

base, platform_name, clang_sha = layout()
stamp = base / "verified.json"
if not stamp.is_file():
    temp = pathlib.Path(tempfile.mkdtemp(prefix=TARGET_PLATFORM+"-plugin-toolchain-", dir=base.parent))
    try:
        clang_zip = temp / "clang.zip"
        isim_tar = temp / "isim.tar.gz"
        download("https://chrome-infra-packages.appspot.com/dl/fuchsia/third_party/clang/"
                 + platform_name + "/+/git_revision:" + CLANG_REV, clang_zip)
        require_digest(clang_zip, clang_sha)
        run(["unzip", "-q", str(clang_zip), "-d", str(temp / "clang")], 180)
        clang_zip.unlink()
        isim_name = "isim-" + ISIM_VERSION + "-linux-x86_64"
        download("https://github.com/kolabs-dev/isim/releases/download/v" + ISIM_VERSION
                 + "/" + isim_name + ".tar.gz", isim_tar)
        require_digest(isim_tar, ISIM_SHA)
        # The upstream public compatibility SDK is not an iPhoneOS SDK.
        # Extract ONLY headers, never executable tools or OS implementation files.
        frameworks = None
        patterns = ["*/sdk/usr/include/*"]
        if IS_MACOS:
            archive_listing = subprocess.check_output(["tar","-tzf",str(isim_tar)],
                                                      text=True, timeout=120)
            frameworks = [n for n in MACOS_SHARED_FRAMEWORKS
                          if "/"+n+".framework/Headers/" in archive_listing]
            if "Foundation" not in frameworks:
                raise ValueError("Public shared Foundation headers absent")
            patterns += ["*/sdk/System/Library/Frameworks/"+n+".framework/Headers/*"
                         for n in frameworks]
            print("macOS target shared public header view:", frameworks, flush=True)
        else:
            patterns += ["*/sdk/System/Library/Frameworks/*/Headers/*"]
        run(["tar", "-xzf", str(isim_tar), "--no-same-owner", "--no-same-permissions",
             "-C", str(temp), "--wildcards", *patterns], 180)
        isim_tar.unlink()
        sdk = temp / isim_name / "sdk"
        header = sdk / "usr/include/TargetConditionals.h"
        original = header.read_text()
        text = original
        for name, v in TARGET_MACROS.items():
            text, n = re.subn(r"(?m)^#define "+name+r" [01]$", f"#define {name} {v}", text)
            if n != 1:
                raise ValueError(f"Unexpected compatibility header definition for {name}")
        original_sum = hashlib.sha256(original.encode()).hexdigest()
        header.write_text(text)
        corrections = []
        if not IS_MACOS:
            # Apple's public ObjC constant (not its newer Swift spelling) was
            # introduced in iOS 15.4. The pinned public compatibility source
            # marks it 16.0. Correct precisely this declaration only; do not
            # change deployment level or remove the availability attribute.
            metadata = sdk / "System/Library/Frameworks/UIKit.framework/Headers/UIWindowSceneExtras.h"
            before = metadata.read_text()
            old = "UIKIT_EXTERN NSString *const UIApplicationOpenNotificationSettingsURLString NS_SWIFT_NAME(UIApplication.openNotificationSettingsURLString) API_AVAILABLE(ios(16.0));"
            new = old.replace("ios(16.0)", "ios(15.4)")
            if before.count(old) != 1:
                raise ValueError("Unexpected public compatibility UIKit declaration")
            before_hash = sha256(metadata)
            metadata.write_text(before.replace(old, new))
            corrections.append({"path":str(metadata.relative_to(sdk)),
                "symbol":"UIApplicationOpenNotificationSettingsURLString",
                "introduced_before":"16.0","introduced_after":"15.4",
                "before_sha256":before_hash,"after_sha256":sha256(metadata)})
        if IS_MACOS or IS_GN_CXX:
            # Both public compatibility headers currently spell the exact same
            # Darwin union typedef. Use the original split header (pragma once)
            # instead of declaring a second anonymous union. No layout change.
            wide = sdk/"usr/include/wchar.h"
            split = sdk/"usr/include/sys/_types/_mbstate_t.h"
            before = wide.read_text()
            duplicate = "typedef union { char __mbstate8[128]; long long _mbstateL; } __mbstate_t;\ntypedef __mbstate_t mbstate_t;"
            if before.count(duplicate)!=1 or split.read_text().count(duplicate)!=1:
                raise ValueError("Unexpected public mbstate_t declarations")
            before_hash = sha256(wide)
            wide.write_text(before.replace(duplicate,"#include <sys/_types/_mbstate_t.h>"))
            corrections.append({"path":str(wide.relative_to(sdk)),
                "symbol":"mbstate_t","kind":"deduplicate identical public type declaration using original split header",
                "before_sha256":before_hash,"after_sha256":sha256(wide),
                "original_split_sha256":sha256(split)})
        # Actual Apple public libdispatch declaration returns the global queue
        # subtype. The pinned public compatibility header already defines
        # the genuine subtype and inheritance, but declares a broader return
        # type. Correct only that declaration, not the type layout or runtime.
        dispatch = sdk/"usr/include/dispatch/dispatch.h"
        before = dispatch.read_text()
        old = "FOUNDATION_EXPORT dispatch_queue_t dispatch_get_global_queue(long identifier, unsigned long flags);"
        new = "FOUNDATION_EXPORT dispatch_queue_global_t dispatch_get_global_queue(intptr_t identifier, uintptr_t flags);"
        if before.count(old)!=1:
            raise ValueError("Unexpected public libdispatch declaration")
        before_hash = sha256(dispatch)
        dispatch.write_text(before.replace(old,new))
        corrections.append({"path":str(dispatch.relative_to(sdk)),
            "symbol":"dispatch_get_global_queue","kind":"public return subtype correction",
            "before_sha256":before_hash,"after_sha256":sha256(dispatch)})
        clang = temp / "clang/bin/clang"
        run([str(clang), "--version"], 15)
        macros = subprocess.check_output([str(clang), "-target", TARGET, "-isysroot", str(sdk),
                                          "-x", "c", "-include", "TargetConditionals.h",
                                          "-dM", "-E", "-"], text=True, timeout=20,
                                          input="#if __is_target_environment(simulator)\n#define CHECKER_CLANG_SIMULATOR 1\n#else\n#define CHECKER_CLANG_SIMULATOR 0\n#endif\n")
        for name, value in TARGET_MACROS.items():
            if not re.search(r"(?m)^#define "+name+r" "+str(value)+r"$", macros):
                raise ValueError(f"Preprocessor target macro verification failed: {name}")
        simulator_value = 1 if IS_SIMULATOR else 0
        if not re.search(r"(?m)^#define CHECKER_CLANG_SIMULATOR "+str(simulator_value)+r"$", macros):
            raise ValueError("Actual compiler simulator environment mismatch")
        cpu_builtin = "__x86_64__" if IS_INTEL else "__aarch64__"
        wrong_builtin = "__aarch64__" if IS_INTEL else "__x86_64__"
        if not re.search(r"(?m)^#define "+cpu_builtin+r" 1$", macros) or re.search(r"(?m)^#define "+wrong_builtin+r" ", macros):
            raise ValueError("Compiler architecture builtin mismatch: " + TARGET_ARCH)
        major, minor = map(int, DEPLOYMENT_TARGET.split("."))
        min_version_macro = "__ENVIRONMENT_MAC_OS_X_VERSION_MIN_REQUIRED__" if IS_MACOS else "__ENVIRONMENT_IPHONE_OS_VERSION_MIN_REQUIRED__"
        numeric_minimum = major*10000 + minor*100
        if not re.search(r"(?m)^#define "+min_version_macro+r" "+str(numeric_minimum)+r"$", macros):
            raise ValueError("Compiler minimum deployment macro mismatch: " + min_version_macro)
        (temp / "verified.json").write_text(json.dumps({
            "target":TARGET,"target_platform":TARGET_PLATFORM,"target_macros":TARGET_MACROS,
            "deployment_target":DEPLOYMENT_TARGET,"target_architecture":TARGET_ARCH,"target_environment":TARGET_ENVIRONMENT,"compiler_simulator_environment":bool(simulator_value),"compiler_architecture_builtin":cpu_builtin,"compiler_minimum_macro":{min_version_macro:numeric_minimum},
            "compatibility_sdk_origin":"public isim iOS-origin headers, not Apple SDK",
            "shared_framework_headers":frameworks,"host":platform_name,"clang_revision":CLANG_REV,
            "clang_archive_sha256":clang_sha,"isim_version":ISIM_VERSION,
            "isim_archive_sha256":ISIM_SHA, "target_conditionals_before_sha256":original_sum,
            "target_conditionals_after_sha256":sha256(header), "public_metadata_corrections":corrections}, indent=2)+"\n")
        temp.rename(base)
    finally:
        if temp.exists():
            shutil.rmtree(temp)
else:
    print("Using verified toolchain already prepared in this runner job", flush=True)

raw_headers = os.environ.get("USER_FLUTTER_HEADERS", "")
if raw_headers:
    path = workspace_path(raw_headers, directory=True)
    if not (path / FLUTTER_FRAMEWORK).is_dir():
        raise ValueError(f"Custom include root must contain a {FLUTTER_FRAMEWORK} directory")
else:
    dest = base / "public-flutter-headers" / ENGINE / FLUTTER_FRAMEWORK
    dest.mkdir(parents=True, exist_ok=True)
    def install_header(entry):
        group, name, digest = entry
        path = dest / name
        def git_blob(p):
            data = p.read_bytes()
            return hashlib.sha1(b"blob "+str(len(data)).encode()+b"\0"+data).hexdigest()
        if path.exists() and git_blob(path) == digest:
            return
        tmp = path.with_suffix(".tmp")
        download("https://raw.githubusercontent.com/flutter/flutter/"+ENGINE+
                 "/engine/src/flutter/shell/platform/darwin/"+group+"/framework/Headers/"+name, tmp)
        if git_blob(tmp) != digest:
            raise ValueError(f"Public Flutter header blob mismatch: {name}")
        tmp.replace(path)
    entries = [(group, name, sha) for group, headers in
               ((TARGET_PLATFORM,MACOS_HEADERS if IS_MACOS else IOS_HEADERS),("common",COMMON_HEADERS)) for name,sha in headers.items()]
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(install_header, entries))
    print(f"Verified {len(entries)} actual public Flutter headers at {ENGINE}", flush=True)
print(f"{TARGET}: Toolchain and header preparation complete; no Apple SDK or OS implementation was installed.",
      flush=True)
