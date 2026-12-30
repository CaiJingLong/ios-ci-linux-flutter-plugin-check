# Linux Flutter iPhoneOS plugin compile checker (experimental)

A reusable GitHub composite Action for **compile-only checks of explicitly selected native iOS plugin translation units**, using ordinary Linux x64 or ARM64 runners when macOS runners are congested. It uses the same general approach validated in [ios-ci-linux-lab](https://github.com/CaiJingLong/ios-ci-linux-lab). A successful run means Clang really generated valid physical-device ARM64 iPhoneOS relocatable Mach-O objects, **not** that Xcode could build or run your plugin.

## Quick start

In your own plugin repository, add a workflow such as:

```yaml
name: iOS native compile subset on Linux
on:
  pull_request:
  push:
permissions:
  contents: read
jobs:
  compile-ios-subset:
    runs-on: ubuntu-24.04
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
        with:
          persist-credentials: false
      - uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@26932b2bbc74cdd6b4e0039dbee9b69c24d9db37
        with:
          sources: |
            ios/Classes/MyPlugin.m
            ios/Classes/MyHelper.mm
          include-dirs: |
            ios/Classes
          report-dir: ios-plugin-report
      - uses: actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f
        if: always()
        with:
          name: ios-native-check
          path: ios-plugin-report
```

Replace the source paths with the actual files in your plugin. This example pins the tested immutable implementation; update the SHA only after reviewing a newer validation result. Use `ubuntu-24.04-arm` if you prefer an ARM64 Linux host; both hosts target iPhoneOS ARM64. Run normal macOS CI separately for integration, releases, and important native changes.

## Scope and limits

| Check | This action |
| --- | --- |
| C, C++, Objective-C, Objective-C++ source syntax/type checking | Real Clang object generation, for explicitly selected source files and available compatible headers |
| ARM64 physical iPhoneOS target identification | Validates MH_OBJECT CPU, LC_BUILD_VERSION platform 2 and iOS 15.0 deployment target for every object |
| Flutter native APIs | Genuine public Flutter headers from a pinned Flutter engine source revision, or caller-supplied Flutter include root |
| C/C++ standard library | Available public C headers only; C++ standard-library users must supply compatible target headers (no Linux host STL) |
| Swift | **Unsupported and fails explicitly** when selected |
| CocoaPods / SwiftPM / Xcode project settings / module maps and `@import` | Not resolved or validated; choose independent sources and supply lawful compatible include dirs |
| Apple frameworks | Compatibility declarations are incomplete; absent/mismatched declarations can cause false positives or false negatives compared with Xcode |
| Linking, binary dependency compatibility, code signing, iOS simulator or actual device | **Not checked**; macOS/device test remains mandatory |

Nor does it test Flutter/Dart code; run `flutter analyze` and `flutter test` independently on Linux. This action is for early diagnostic signal, not final acceptance or replacement of the macOS job. It does not ship or attempt to obtain an Apple-proprietary SDK. It uses a public compatibility-header snapshot from an open-source project, without linking its runtime or inventing missing framework implementations. A header mismatch is a real blocker for this checker; do not patch around unknown API signatures just to obtain a green result.

## Inputs and reports

- `sources` (required): newline-delimited explicit workspace-relative paths to .c/.cc/.cpp/.cxx/.m/.mm sources. Selected Swift or other unsupported files must fail. An empty list is an error; it never silently passes.
- `include-dirs`: newline-delimited workspace-relative include directories; add ordinary plugin-local or verified dependency headers as needed.
- `flutter-headers`: optional workspace-relative folder containing the `Flutter/` include subtree. Use this with headers corresponding to your project's Flutter release. Default is a publicly available header set pinned to Flutter 3.50.3 engine source. The supplied headers are not a linked Flutter.framework.
- `report-dir`: a new workspace-relative directory (default `ios-plugin-report`).
- `timeout-seconds`: per-source time limit (default 120, range 1 to 600).
- `arc`: enable Objective-C ARC (default true).

The compiler receives direct argv, no arbitrary shell fragments or arbitrary compiler flags. Workspace paths cannot escape through symlinks. Each source produces a separate log, and a successful source produces a native relocatable .o plus SHA-256 and Mach-O metadata in `report.json`. The overall action fails unless **every selected source** produces a verified object. The report distinguishes compile errors, timeouts, unsupported sources and invalid objects. It contains actual requested source paths and their SHA-256, actual compiler command, per-source time, compiler/compatibility archive provenance, counts, and target identity. The compiler runs with periodic heartbeat and diagnostics streamed to the GitHub log.

## Reproducible inputs

- Flutter engine revision `95122026668d749d712dbdb069255e7385e5029f` — actual public source header files pinned by their Git blob IDs.
- Flutter upstream pinned Linux Clang 24 revision `07d67299a15ce03b053736e2d31a668ee0576987` — verified host-specific ZIP SHA-256.
- [isim](https://github.com/kolabs-dev/isim) v0.36.0 public compatibility package — verified SHA-256; extracts only its public headers, no runtime or prebuilt object libraries. Limited target-condition macro corrections are explicit and checked by the compiler preprocessor. No other source or header adaptations.
- Target fixed to `arm64-apple-ios15.0` (not the Linux host, not simulator).
- Toolchain downloads are independent from plugin compilation. Within a runner job the prepared inputs are reused; each check writes its own clean report and artifacts. No engine build required.
- CI checks unchanged real native source subset from FlutterCandies [photo_manager](https://github.com/fluttercandies/flutter_photo_manager/tree/464abb67dbc34eed4f343a84f3b8dc3de9f39c7a) at exact commit, plus C/C++/ObjC/ObjC++ fixtures, intentional compile-error and unsupported-Swift controls. Results must come from actual [workflow logs](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/workflows/self-test.yml).

All upstream sources and their licenses remain in their original repositories. The self-test checks out the pinned photo_manager repository without modifying or republishing its files. This repository contains original checker code, not third-party framework implementations.

## Verified baseline (2026-12-30)

[Dual Linux CI](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692324018) passed on Ubuntu x64 and ARM64. Each host created 4/4 fixture objects (C, C++, ObjC using the real FlutterStandardMessageCodec API, ObjC++) and 3/3 unmodified photo_manager helper objects: `NSObject+SafeCheck.m`, `NSString+PM_COMMON.m`, and `Reply.m`. The intentional undeclared identifier failed genuine Clang compilation; selecting Swift failed explicitly. Both positive/negative assertions passed. The artifacts contain the actual objects and JSON logs [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692324018/artifacts/18215079656) / [ARM64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692324018/artifacts/18215608411).

An additional independent [integration-header probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/workflows/native-plugin-probe.yml) tests the exact unmodified `ff_native_screenshot` native registration and Pigeon channel bridge at commit `74525b1426c1b5417ce39b6728923405d2f59a00`. This deliberately exercises the full Flutter umbrella header and UIKit compatibility; it may fail due incomplete public headers, independently from the baseline. A green compile is not a plugin link or device validation.

**Measured umbrella-header boundary:** the [ff_native_screenshot compatibility probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692557685) on x64 Linux reported 0/2 device objects. Both genuine sources stopped with a fatal error in real `FlutterPlugin.h`: `UserNotifications/UNUserNotificationCenter.h` is not available in the public compatibility SDK. [Exact report and logs](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692557685/artifacts/18215494038). This is a checker coverage limitation, not evidence that ff_native_screenshot fails to build with Xcode. No header stand-ins or source rewrites are used to make this test appear green. The independent narrow-header fixture and photo_manager subset remain verified.
