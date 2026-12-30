"""Fixed public toolchain and header provenance for the experimental checker."""
import os
import pathlib
import platform
import re

ENGINE = "95122026668d749d712dbdb069255e7385e5029f"
CLANG_REV = "07d67299a15ce03b053736e2d31a668ee0576987"
ISIM_VERSION = "0.36.0"
ISIM_SHA = "d8c53a24daa9eddbad0bc8e51efe93d3854c9f2d868f3d7f452102aa34746520"
TARGET = "arm64-apple-ios15.0"
CLANGS = {
    "x86_64": ("linux-amd64", "6b657ccd9ca05c6b9e4458181ec71f1dbaf7122a5e6df7aaaec381a31ab34bd3"),
    "aarch64": ("linux-arm64", "d9184447ddffff3697036c312e6faf884f27ccb6889475737ee3e6d1e7603861"),
}
IOS_HEADERS = {
    "Flutter.h":"54e1cd3ea19ec8588fee49559519290f9f26103d",
    "FlutterAppDelegate.h":"ba4b309bc180baf1fa2c32050dff4e3b5002c22a",
    "FlutterCallbackCache.h":"b6e331d445b6a629ccefeb2ccc1923a3df9c12ab",
    "FlutterEngine.h":"16f0849f05182ef3547ea9fb71e6dc4720097d98",
    "FlutterEngineGroup.h":"d4e951e556cd88738a01a2c3b36cc5ea5b6ce088",
    "FlutterHeadlessDartRunner.h":"dc0dc1edc00ffa6ceb7dcc027cf3c89c3fd65e10",
    "FlutterPlatformViews.h":"4742bfe8ebaa2c38e3447718b31812ac24cd5e15",
    "FlutterPlugin.h":"50ab59691b53ec081ec94d238f57755539292e09",
    "FlutterPluginAppLifeCycleDelegate.h":"95d1e611e495019aaf08c8a1f0126a1560b7f695",
    "FlutterSceneDelegate.h":"2238d73338dee971e27750af14c6bc166f943fdf",
    "FlutterSceneLifeCycle.h":"72f1568a4abef051fff30f3ae62b16cbd89dda4a",
    "FlutterViewController.h":"38fe1f8c10904f6dc59ca9420aece2a72be3d8ab",
}
COMMON_HEADERS = {
    "FlutterBinaryMessenger.h":"eb0186fd223c56e45717e44c01932b4e88c510f3",
    "FlutterChannels.h":"b88b78a901afa7aebdad42890aa360340949ed53",
    "FlutterCodecs.h":"93e1d32d93ebd605a6c7794b638f4642b820f31a",
    "FlutterDartProject.h":"c1fd8db5053b82b9e474daff07b30aa3e144f21b",
    "FlutterHourFormat.h":"e33e1a0ac66a62b7c8990066f9dc9903598e739c",
    "FlutterMacros.h":"7f53b41334ab8d8299578b0aae9483074b9f05ef",
    "FlutterTexture.h":"9b6e21ebd8b4a47fb5748a9d1c4838384de19ec7",
}

def layout():
    if platform.system() != "Linux" or platform.machine() not in CLANGS:
        raise ValueError("Linux x86_64 / aarch64 runner required")
    arch, sha = CLANGS[platform.machine()]
    base = pathlib.Path(os.environ["RUNNER_TEMP"]) / ("ios-plugin-check-v1-" + sha[:12] + "-" + ISIM_SHA[:12])
    return base, arch, sha

def workspace_path(raw, exist=True, directory=None):
    root = pathlib.Path(os.environ["GITHUB_WORKSPACE"]).resolve(strict=True)
    rel = pathlib.Path(raw)
    if not raw or rel.is_absolute() or ".." in rel.parts or re.search(r"[\x00-\x1f]", raw):
        raise ValueError("Expected a non-empty workspace-relative path: " + repr(raw))
    p = (root / rel).resolve(strict=exist)
    if not p.is_relative_to(root):
        raise ValueError("Path leaves the checkout: " + repr(raw))
    if exist and directory is True and not p.is_dir():
        raise ValueError("Include path is not a directory: " + repr(raw))
    if exist and directory is False and not p.is_file():
        raise ValueError("Source is not a file: " + repr(raw))
    return p
