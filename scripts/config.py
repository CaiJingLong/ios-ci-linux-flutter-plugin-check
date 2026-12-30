"""Fixed public toolchain and header provenance for the experimental checker."""
import os
import pathlib
import platform
import re

ENGINE = "95122026668d749d712dbdb069255e7385e5029f"
CLANG_REV = "07d67299a15ce03b053736e2d31a668ee0576987"
ISIM_VERSION = "0.36.0"
ISIM_SHA = "d8c53a24daa9eddbad0bc8e51efe93d3854c9f2d868f3d7f452102aa34746520"
TARGET_PLATFORM = os.environ.get("CHECK_PLATFORM", "ios")
if TARGET_PLATFORM not in ("ios", "macos"):
    raise ValueError("target-platform must be ios or macos")
IS_MACOS = TARGET_PLATFORM == "macos"
TARGET_ENVIRONMENT = os.environ.get("CHECK_TARGET_ENVIRONMENT", "native")
if TARGET_ENVIRONMENT not in ("native", "simulator"):
    raise ValueError("target-environment must be native or simulator")
IS_SIMULATOR = TARGET_ENVIRONMENT == "simulator"
if IS_SIMULATOR and IS_MACOS:
    raise ValueError("simulator target-environment is only valid for iOS")
TARGET_ARCH = os.environ.get("CHECK_TARGET_ARCH", "arm64")
if TARGET_ARCH not in ("arm64", "x86_64"):
    raise ValueError("target-architecture must be arm64 or x86_64")
if not IS_MACOS and TARGET_ARCH != "arm64":
    raise ValueError("Supported iOS device and simulator targets require arm64")
IS_INTEL = TARGET_ARCH == "x86_64"
IS_GN_CXX = bool(os.environ.get("CHECK_CXX_FLUTTER_GN_HEADERS", ""))
DEFAULT_DEPLOYMENT_TARGET = ("10.15" if IS_INTEL else "11.0") if IS_MACOS else "15.0"
DEPLOYMENT_TARGET = os.environ.get("CHECK_DEPLOYMENT_TARGET", "") or DEFAULT_DEPLOYMENT_TARGET
# Canonical version only: no shell fragments, leading zeros, whitespace, patches
# or impossible ARM64 macOS deployment versions. This is an experimental
# compiler target range, not a list of supported SDK or OS releases.
if not re.fullmatch(r"(?:[1-9][0-9])\.(?:0|[1-9][0-9]?)", DEPLOYMENT_TARGET):
    raise ValueError("deployment-target must use canonical major.minor (e.g. 13.0)")
major, minor = map(int, DEPLOYMENT_TARGET.split("."))
if IS_MACOS and DEPLOYMENT_TARGET != DEFAULT_DEPLOYMENT_TARGET:
    raise ValueError("Experimental macOS target requires " + TARGET_ARCH + " deployment " + DEFAULT_DEPLOYMENT_TARGET)
if not IS_MACOS and not (13 <= major <= 27 and 0 <= minor <= 9):
    raise ValueError("experimental iOS deployment target must be between 13.0 and 27.9")
if IS_SIMULATOR and major < 15:
    raise ValueError("Experimental ARM64 simulator target requires iOS 15.0 or newer")
TARGET = TARGET_ARCH + "-apple-" + ("macos" if IS_MACOS else "ios") + DEPLOYMENT_TARGET + ("-simulator" if IS_SIMULATOR else "")
PLATFORM_LABEL = "macOS" if IS_MACOS else ("iOS Simulator" if IS_SIMULATOR else "iOS")
MACHO_PLATFORM = 1 if IS_MACOS else (7 if IS_SIMULATOR else 2)
MACHO_CPU = 0x01000007 if IS_INTEL else 0x0100000c
MINIMUM_OS = DEPLOYMENT_TARGET + ".0"
MACHO_MINIMUM_OS = (major << 16) | (minor << 8)
FLUTTER_FRAMEWORK = "FlutterMacOS" if IS_MACOS else "Flutter"
TARGET_MACROS = {
    "TARGET_OS_MAC": 1, "TARGET_OS_IPHONE": 0 if IS_MACOS else 1,
    "TARGET_OS_IOS": 0 if IS_MACOS else 1, "TARGET_OS_OSX": 1 if IS_MACOS else 0,
    "TARGET_OS_SIMULATOR": 1 if IS_SIMULATOR else 0, "TARGET_IPHONE_SIMULATOR": 1 if IS_SIMULATOR else 0,
    "TARGET_CPU_ARM64": 0 if IS_INTEL else 1, "TARGET_CPU_X86_64": 1 if IS_INTEL else 0, "TARGET_OS_ISIM": 0,
}
# The upstream compatibility SDK is iOS-origin, NOT an Apple macOS SDK.
# Only known shared framework headers are extracted into its macOS target view.
MACOS_SHARED_FRAMEWORKS = (
    "Foundation","CoreFoundation","CoreGraphics","CoreMedia","CoreVideo",
    "QuartzCore","Metal","AVFoundation","AVFAudio","Photos","ImageIO",
    "CoreLocation","UniformTypeIdentifiers","Security","SystemConfiguration",
    "AudioToolbox","CoreAudio","CoreAudioTypes","CoreText","CoreImage","Network","Accelerate","CoreBluetooth",
)
MACOS_HEADERS = {
    "FlutterMacOS.h":"f79332512f8b5e85c6e89e72c674e50a0dc07cb2",
    "FlutterPluginMacOS.h":"8cc14928e1f8858cfc6bd4c07d0cafa09a7bfbb1",
    "FlutterViewController.h":"f20aea4125c9a309ee62ad0de2f863271ab5d0c7",
    "FlutterEngine.h":"306bfceb08b79352f69dd0df54579c0c297b21e4",
    "FlutterAppDelegate.h":"9390a011655dd21ec90588ff5ba95547a7463eea",
    "FlutterPlatformViews.h":"2f35b898c3df3fecf499f4e16e47e96a019f8a00",
    "FlutterAppLifecycleDelegate.h":"85ce96aa65c517aabaeb5309fba73171911c40ff",
    "FlutterPluginRegistrarMacOS.h":"2516f6ae1a3275d5d86664b7ebc435d812cf015f",
}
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
    base = pathlib.Path(os.environ["RUNNER_TEMP"]) / (TARGET_PLATFORM + "-plugin-check-v5-" + sha[:12] + "-" + ISIM_SHA[:12])
    if IS_GN_CXX:
        base = base.with_name(base.name + "-flutter-gn-cxx")
    if IS_SIMULATOR:
        base = base.with_name(base.name + "-sim-arm64")
    if IS_INTEL:
        base = base.with_name(base.name + "-x86_64-min" + DEPLOYMENT_TARGET)
    if DEPLOYMENT_TARGET != DEFAULT_DEPLOYMENT_TARGET:
        base = base.with_name(base.name + "-min" + DEPLOYMENT_TARGET)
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
