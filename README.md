# Linux Flutter iOS/macOS native plugin compile checker (experimental)

A reusable GitHub composite Action for **compile-only checks of explicitly selected native iOS or macOS plugin translation units**, using ordinary Linux x64 or ARM64 runners when macOS runners are congested. It uses the same general approach validated in [ios-ci-linux-lab](https://github.com/CaiJingLong/ios-ci-linux-lab). A successful run means Clang really generated valid ARM64 iPhoneOS, opt-in ARM64 iOS Simulator, or ARM64/Intel macOS relocatable Mach-O objects (as selected), **not** that Xcode could build or run your plugin.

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
      - uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@198b26c5fc01d82aa8e96c2f76bc870ebe6dc660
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
| Native target identification | Validates MH_OBJECT CPU (ARM64 or opt-in x86_64 macOS), LC_BUILD_VERSION platform 2 (iPhoneOS), 7 (opt-in ARM64 iOS Simulator), or 1 (macOS), and actual selected minimum for every object |
| Flutter native APIs | Genuine public Flutter or FlutterMacOS headers from a pinned Flutter engine source revision, or caller-supplied Flutter include root |
| C/C++ standard library | Public C headers; experimental macOS C++ consumer support verified using official LLVM CMake-generated target libc++ headers supplied as explicit include dirs (no Linux host STL). Official iOS libc++ CMake generation remains blocked; a separate opt-in private Flutter GN public header profile is measured for iPhoneOS ARM64 15.0 as described below. It is not Apple's system libc++ ABI. |
| Swift | **Unsupported and fails explicitly** when selected |
| CocoaPods / SwiftPM / Xcode project settings / dependency module discovery | Not resolved or validated; explicit caller-supplied Clang module maps for Objective-C/Objective-C++ are supported for selected compatible headers |
| Apple frameworks | Compatibility declarations are incomplete; absent/mismatched declarations can cause false positives or false negatives compared with Xcode |
| Linking, binary dependency compatibility, code signing, iOS Simulator execution or actual device execution | **Not checked**; macOS/device test remains mandatory |

Nor does it test Flutter/Dart code; run `flutter analyze` and `flutter test` independently on Linux. This action is for early diagnostic signal, not final acceptance or replacement of the macOS job. It does not ship or attempt to obtain an Apple-proprietary SDK. It uses a public compatibility-header snapshot from an open-source project, without linking its runtime or inventing missing framework implementations. A header mismatch is a real blocker for this checker; do not patch around unknown API signatures just to obtain a green result. SDK-version conditional code and availability still depend on the actual Xcode SDK; matching the device Mach-O target does not establish equivalent preprocessing or runtime ABI coverage.

## Inputs and reports

- `target-platform`: `ios` (default, ARM64 iPhoneOS 15.0) or `macos` (default ARM64 macOS 11.0; experimental Intel macOS 10.15). Separate prepared target header views and exact target identity checks.
- `target-environment`: `native` (default iPhoneOS device or macOS) or `simulator` (experimental ARM64 iOS-only compile target; never execution).
- `target-architecture`: `arm64` (default for both platforms), or `x86_64` (opt-in macOS only; the iOS Simulator lane is ARM64 only).
- `deployment-target`: optional canonical iOS major.minor target minimum (device 13.0–27.9, simulator 15.0–27.9 experimental compiler range), defaults to 15.0; macOS supports fixed ARM64 11.0 or Intel 10.15 according to the selected architecture.
- `strict-availability`: `true` enables Clang unguarded availability errors; `false` (default) keeps the prior baseline. See the deployment diagnostic lane below.
- `sources` (required): newline-delimited explicit workspace-relative paths to .c/.cc/.cpp/.cxx/.m/.mm sources. Selected Swift or other unsupported files must fail. An empty list is an error; it never silently passes.
- `include-dirs`: newline-delimited workspace-relative include directories; add ordinary plugin-local or verified dependency headers as needed.
- `flutter-headers`: optional workspace-relative folder containing the `Flutter/` include subtree. Use this with headers corresponding to your project's Flutter release. Default is publicly available platform-specific Flutter/FlutterMacOS headers pinned to the Flutter 3.50.3 engine source. Supply the corresponding `Flutter/` or `FlutterMacOS/` include subtree when overriding. The supplied headers are not a linked Flutter.framework.
- `module-maps`: optional newline-delimited workspace-relative explicit `.modulemap` files for Objective-C/Objective-C++; only opt-in modules are enabled, implicit module-map discovery is disabled, and every map SHA-256 is recorded. Header/module dependencies must be valid and supplied by the caller; this does not resolve CocoaPods or SPM or verify their original module graph.
- `report-dir`: a new workspace-relative directory (default `ios-plugin-report`).
- `compatibility-profile`: optional public header-forwarding and narrow public declaration adapter for the real Flutter umbrella header; defaults to `none`. Set `flutter-umbrella` for iOS or `macos-appkit` for macOS only if your selected Objective-C/Objective-C++ sources need the measured public compatibility profile. Its adapter file hashes are included in the report.
- `cxx-flutter-gn-headers`: optional workspace-relative prepared public Flutter GN private ABI C++ header root. Only native iPhoneOS ARM64 15.0 is measured; this profile has exact pinned config/assertion headers and explicitly different private libc++ ABI. Default is empty, normal compiler/target and strict OS diagnostics unchanged.
- `cxx-standard`: finite enum `11`, `14`, `17`, `20`, or `23` (default `17`), applies to C++/Objective-C++. The numeric selection is recorded and passed as the exact Clang language standard; no arbitrary flags.
- `timeout-seconds`: per-source time limit (default 120, range 1 to 600).
- `arc`: enable Objective-C ARC (default true).

The compiler receives direct argv, no arbitrary shell fragments or arbitrary compiler flags. Workspace paths cannot escape through symlinks. Each source produces a separate log, and a successful source produces a native relocatable .o plus SHA-256 and Mach-O metadata in `report.json`. The overall action fails unless **every selected source** produces a verified object. The report distinguishes compile errors, timeouts, unsupported sources and invalid objects. It contains actual requested source paths and their SHA-256, actual compiler command, per-source time, compiler/compatibility archive provenance, counts, and target identity. The compiler runs with periodic heartbeat and diagnostics streamed to the GitHub log.

## Reproducible inputs

- Flutter engine revision `95122026668d749d712dbdb069255e7385e5029f` — actual public source header files pinned by their Git blob IDs.
- Flutter upstream pinned Linux Clang 24 revision `07d67299a15ce03b053736e2d31a668ee0576987` — verified host-specific ZIP SHA-256.
- [isim](https://github.com/kolabs-dev/isim) v0.36.0 public compatibility package — verified SHA-256; extracts only its public headers, no runtime or prebuilt object libraries. Limited target-condition macro corrections are explicit and checked by the compiler preprocessor. The default checker also applies the documented exact public UIKit notification URL availability metadata correction. The opt-in [`flutter-umbrella` profile](compat/flutter-umbrella/README.md) adds only the documented, measured public-header forwarding and declaration supplement, versioned separately from the prepared SDK.
- Default actual compiler target `arm64-apple-ios15.0` (optional explicit iOS minimum) or `arm64-apple-macos11.0`; optional experimentally verified `x86_64-apple-macos10.15` or `arm64-apple-ios15.0-simulator` (distinct true target, never Linux or mislabeled device output). macOS target view retains only the measured shared framework header directories from the iOS-origin public compatibility SDK; UIKit is deliberately absent. The optional narrow [`macos-appkit` profile](compat/macos-appkit/README.md) provides explicitly documented public declarations; this is **not** an authentic macOS SDK.
- Toolchain downloads are independent from plugin compilation. Within a runner job the prepared inputs are reused; each check writes its own clean report and artifacts. No engine build required.
- CI checks unchanged real native source subset from FlutterCandies [photo_manager](https://github.com/fluttercandies/flutter_photo_manager/tree/464abb67dbc34eed4f343a84f3b8dc3de9f39c7a) at exact commit, plus C/C++/ObjC/ObjC++ fixtures, intentional compile-error and unsupported-Swift controls. Results must come from actual [workflow logs](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/workflows/self-test.yml).

All upstream sources and their licenses remain in their original repositories. The self-test checks out the pinned photo_manager repository without modifying or republishing its files. This repository contains original checker code, not third-party framework implementations.

## Verified baseline (2026-12-30)

[Dual Linux CI](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692324018) passed on Ubuntu x64 and ARM64. Each host created 4/4 fixture objects (C, C++, ObjC using the real FlutterStandardMessageCodec API, ObjC++) and 3/3 unmodified photo_manager helper objects: `NSObject+SafeCheck.m`, `NSString+PM_COMMON.m`, and `Reply.m`. The intentional undeclared identifier failed genuine Clang compilation; selecting Swift failed explicitly. Both positive/negative assertions passed. The artifacts contain the actual objects and JSON logs [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692324018/artifacts/18215079656) / [ARM64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692324018/artifacts/18215608411).

An additional independent [integration-header probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/workflows/native-plugin-probe.yml) tests the exact unmodified `ff_native_screenshot` native registration and Pigeon channel bridge at commit `74525b1426c1b5417ce39b6728923405d2f59a00`. This deliberately exercises the full Flutter umbrella header and UIKit compatibility; it may fail due incomplete public headers, independently from the baseline. A green compile is not a plugin link or device validation.

**Measured umbrella-header boundary:** the [ff_native_screenshot compatibility probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692557685) on x64 Linux reported 0/2 device objects. Both genuine sources stopped with a fatal error in real `FlutterPlugin.h`: `UserNotifications/UNUserNotificationCenter.h` is not available in the public compatibility SDK. [Exact report and logs](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52692557685/artifacts/18215494038). This is a checker coverage limitation, not evidence that ff_native_screenshot fails to build with Xcode. No header stand-ins or source rewrites are used to make this test appear green. The independent narrow-header fixture and photo_manager subset remain verified.

## Resolved: real Flutter umbrella header and complete native registration sources (opt-in)

The follow-up [dual-host CI 52693704617](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52693704617) passed at tested implementation `ced7687fdec15dbe4743c6373695b432edd7a003`. Both x86 and ARM Linux hosts generated **2/2 physical iOS ARM64 native objects** from the exact, unmodified `ff_native_screenshot` Objective-C registration and Pigeon bridge source files. Its native `ios/Classes` contains these two `.m` translation units. The public notification protocol/option fixture also produced 1/1 native object, while the intentional undeclared symbol still failed genuine compilation. The default-profile [baseline CI](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52693704549) passed on both hosts with the same implementation. The full probe jobs took about 21–24 seconds in this single observed run, including setup, not a universal time estimate.

Actual reports and objects: [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52693704617/artifacts/18216883869) · [ARM64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52693704617/artifacts/18216418929). The first failing probe above was not an Xcode failure; the measured missing declarations were supplied by forwarding the true pinned public compatibility headers (`UserNotifications`, `CVPixelBuffer`, `_isim_cdefs`) and adding two publicly documented UIKit class forward declarations. The public app-extension unavailable annotation is kept as a real Clang availability attribute. The original Flutter and plugin imports remain unchanged. No Apple SDK or notification runtime is obtained or fabricated. See the [profile provenance](compat/flutter-umbrella/README.md).

Example for a plugin that directly imports the Flutter umbrella header:

```yaml
- uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@ced7687fdec15dbe4743c6373695b432edd7a003
  with:
    sources: |
      ios/Classes/FfNativeScreenshotPlugin.m
      ios/Classes/ScreenshotApi.m
    compatibility-profile: flutter-umbrella
    report-dir: ios-native-probe
```

Adapt the two source paths to your plugin. Only this specific native source set has been proven to compile under this profile; other plugins may require unsupported framework headers, dependencies, Swift, CocoaPods, SwiftPM or real Xcode settings. A physical iPhoneOS Mach-O object is **not** a linked Flutter plugin, a signed app, a passing macOS build, or a proven actual-device result. Keep the authoritative macOS build/integration test for protected branches/releases.

## macOS native source checking

The actual macOS target is implemented independently from the iOS target. The checker invokes pinned Clang with `arm64-apple-macos11.0`, verifies target preprocessing (`TARGET_OS_OSX=1`, `TARGET_OS_IOS=0`, `TARGET_OS_IPHONE=0`) and checks every actual object for macOS `LC_BUILD_VERSION` platform **1**, CPU ARM64, deployment 11.0. It downloads genuine `FlutterMacOS` platform headers and common headers from the pinned public Flutter sources, not iOS headers renamed to macOS. `macos-appkit` supplements only the measured public AppKit declaration subset. No proprietary SDK, binary OS implementations, symbol stubs, or Swift target modules are supplied.

```yaml
- uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@198b26c5fc01d82aa8e96c2f76bc870ebe6dc660
  with:
    target-platform: macos
    compatibility-profile: macos-appkit
    sources: |
      macos/Classes/MyPlugin.m
    report-dir: macos-native-report
```

Replace the source path. Both Ubuntu x64 and ARM64 hosts produce the same target platform/CPU (arm64 macOS); separate x86_64 macOS output is not yet supported. Pure Swift remains explicitly unsupported. The authoritative macOS SDK build remains necessary for Xcode/CocoaPods/SwiftPM integration, complete AppKit/API checks, linking and runtime validation.

### Real plugin capacity survey, 2026-12-30

Version/commit are pinned and upstream sources unchanged. The first [four-way survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52697098814) measured actual source-object coverage on x64/ARM64 Linux for both device targets. A focused [follow-up investigation](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698178946) added measured public declarations/forwarders for media/Foundation/SQLite-adjacent APIs; it rechecked only photo_manager and sqflite_darwin. **Each count below was identical on both Linux host architectures**. Counts are selected original native source inputs, not package quality or link success. A red survey means at least one real source cannot compile under this environment; reports show per-source status and diagnostic, not all checks falsely green.

| Actual package/source | iOS first → follow-up | macOS first → follow-up | Measured result/remaining limitation |
|---|---:|---:|---|
| [photo_manager 3.13.0](https://pub.dev/packages/photo_manager) at [464abb67…](https://github.com/fluttercandies/flutter_photo_manager/tree/464abb67dbc34eed4f343a84f3b8dc3de9f39c7a) | 8/10 → **9/10** | 7/10 → **8/10** | Real plugin registration, result handler, converter, file, SHA256, logging, image conversion, Photos filtering; iOS also AVAsset split-header cache source. Remaining iOS PMPlugin has selector/SDK-version branch coverage gap; macOS PMPlugin imports unavailable PhotosUI and PMCacheContainer's iOS-origin AVFoundation umbrella imports UIKit deliberately excluded from macOS view. |
| [sqflite_darwin 2.4.6](https://pub.dev/packages/sqflite_darwin/versions/2.4.6), exact [pub archive](https://pub.dev/api/archives/sqflite_darwin-2.4.6.tar.gz) SHA256 `6ef57df819b502e306d0b58ba6cb614952d294b825c003feba3c47764c20a825` | 0/8 → **8/8** | 0/8 → **8/8** | All eight production Objective-C translation units compiled, including native plugin registration, SQLite database/result/queue/operation code. Prior blockers were genuine public `__deprecated_msg`, `uint`, missing Foundation selectors and HFS declarations. No SQLite linking/database behavior tested. |
| [flutter_image_compress_common 1.2.0](https://pub.dev/packages/flutter_image_compress_common), [c5c27636…](https://github.com/fluttercandies/flutter_image_compress/tree/c5c27636ef973e7e460622d48af9d96a7ec2cfdd) | **3/5** (first survey) | — | Real ImageCompressPlugin registration, UIImage+scale, CompressListHandler passed. Other two require modules (`@import`), genuine SDWebImage/SDWebImageWebPCoder dependencies and more CoreImage/ImageIO coverage. Not re-run for unrelated header changes. |
| [flutter_webrtc](https://pub.dev/packages/flutter_webrtc), source manifest 1.8.0 at [22ee120e…](https://github.com/flutter-webrtc/flutter-webrtc/tree/22ee120e6fe44e00267b03bfb55012b35c15245e), genuine ObjC++ FlutterRTCAudioSink.mm | **0/1** | **0/1** | iOS missing genuine WebRTC/WebRTC.h external dependency; macOS first fails iOS-origin AVFoundation compatibility umbrella importing UIKit. These aren't proven upstream plugin defects; no WebRTC stand-ins or guessed API definitions. |
| [path_provider_foundation 2.5.1](https://pub.dev/packages/path_provider_foundation/versions/2.5.1), [eda03017…](https://github.com/flutter/packages/tree/eda03017e13a606d062c8a4fb675b214ff56bed9/packages/path_provider/path_provider_foundation), genuine Swift PathProviderPlugin | **unsupported** | **unsupported** | Actual `.swift` source selected on both targets and explicitly rejected without silently passing; Swift target compiler/runtime/modules not established. Latest 2.6.1 is Dart/FFI rather than this historical native Swift implementation. |

The table excludes example projects/tests. It deliberately labels compile-only source coverage; it does not establish runtime, full plugin binary, CocoaPods/SPM, framework linker compatibility or API availability equivalence. User can run the full survey manually or the focused source survey separately, instead of repeating unrelated probes.

First survey artifacts: [iOS x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52697098814/artifacts/18217974226) / [iOS ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52697098814/artifacts/18217688012), [macOS x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52697098814/artifacts/18219150071) / [macOS ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52697098814/artifacts/18217694728).

Follow-up actual per-source reports & objects: [iOS x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698178946/artifacts/18219595080) / [iOS ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698178946/artifacts/18218652051), [macOS x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698178946/artifacts/18217479815) / [macOS ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698178946/artifacts/18219450328). The shared public declaration supplement is documented in [`compat/shared-public`](compat/shared-public/README.md). It uses no OS implementations; the public header inputs remain immutable and the per-profile added files are independently hashed.

### macOS target and declaration ABI regression evidence

[Final macOS regression 52698506335](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698506335) at `81013c28b2bd989db7e0194a1d4bf6187466ed30` is green on both Ubuntu x64 and ARM64: **5/5 actual ARM64 macOS objects per host** including C target macro test, genuine FlutterMacOS ObjC registration, ObjC++ registration API fixture, public AppKit image enum/method fixture, and Objective-C++ fixture referencing public external symbols. Pinned `llvm-nm` verifies the actual undefined external symbol names `_NSFileTypeForHFSTypeCode`, `_NSHFSTypeCodeFromFileType`, `_NSImageCompressionFactor` are unmangled C linkage. These are declarations only; no system symbols are provided or linked. Nonexistent Flutter registrar method and intentionally wrong iOS-only platform fixture still fail genuine Clang compilation. [x64 artifacts](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698506335/artifacts/18219680445) / [ARM artifacts](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698506335/artifacts/18219496107).

No regression: [iOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52697098754) both hosts 7/7 verified, [iOS umbrella/contact declaration checks](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52698179039) both hosts pass real ff_native_screenshot 2/2 plus notification fixture and intentional error control. The focused plugin counts above were measured at `a9bee43418004021f667189d01d1d0758279fa76`; the newer macOS-only declaration fix retains actual C linkage and was independently checked in the dedicated macOS self-test, not by needlessly repeating the already validated whole survey. To re-run the focused survey on a later ref, dispatch it manually.

## Expanded native compatibility and external dependency probes

All results below came from **actual ARM64 device/macOS Mach-O object generation on both Ubuntu x64 and ARM64 hosted runners**. Each row counts selected original native source files; no linked plugin, runtime behavior or complete Xcode build is represented. The earlier results remain valid for their exact tested revisions; later code does not retroactively change those reports.

### Public service APIs and strict diagnostics

| Actual source at pinned commit | First / latest selected iOS objects (per host) |
|---|---:|
| [FlutterToast 10.0.3](https://github.com/ponnamkarthik/FlutterToast/tree/3995197d69fc5942a1ba8f99ab80ec222e7f6917), native registration and UIView toast category | **2/2 → 2/2** |
| [open_file_ios 1.1.0](https://github.com/crazecoder/open_file/tree/4c0a9624337b02042d3e35815877dbaa36f41e0a), original OpenFilePlugin | 0/1 → **1/1** |
| [flutter_downloader](https://github.com/fluttercommunity/flutter_downloader/tree/67afa544336544958322c4c3d42be5615e451626), original FlutterDownloaderPlugin | 0/1 → **1/1** |
| [flutter_local_notifications](https://github.com/MaikuB/flutter_local_notifications/tree/0a569e9223400bb9ec55765afa51ef8a62b50a14), original FlutterLocalNotificationsPlugin | **0/1 → 0/1**: remaining genuine incompatible pointer type diagnostic; no compiler downgrade or suppressed error |

[Initial UI/service probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52709194128); [follow-up](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52710105944) (artifacts [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52710105944/artifacts/18223955985) / [ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52710105944/artifacts/18223407540)). The public services supplement only expresses documented APIs, keeps their availability, and uses the actual compatibility headers.

A separate [notification diagnostic contrast](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52713707380) at `673a86edbe31a7e98b63013a1134ff578c67694f` preserves the original plugin as red (0/1) on both hosts: the private method is declared to return an immutable dictionary, while the caller assigns it to a mutable dictionary and subsequently mutates it. A separate hypothetical copy with just that return type corrected produces 1/1 object. **This is not a passing upstream plugin, nor was a change made to the upstream repo.** The same workflow demonstrates the exact public Objective-C UIKit constant availability fix: fixed deployment iOS 15.0, an iOS 15.4 availability guard succeeds and an unguarded reference fails with actual `-Werror=unguarded-availability` on both hosts. The verified public isim header correction records before/after SHA-256, never changes the minimum deployment or disables warnings. [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52713707380/artifacts/18224054507) / [ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52713707380/artifacts/18225327758) reports.

### Actual external dependency modules: image_compress

The [successful dual-host image probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52712804227), implementation `be2ca16b64c231e287fbc3601591b115114e4213`, generated **all five original iOS ObjC translation units** of `flutter_image_compress_common` 1.2.0 at the existing pinned source commit, up from **3/5**. The two previously failed files (CompressHandler.m, CompressFileHandler.m) retain their original `@import` statements. The workflow checks out real [SDWebImage 5.19.0](https://github.com/SDWebImage/SDWebImage/tree/73b9397cfbd902f606572964055464903b1d84c6) and [SDWebImageWebPCoder 0.14.0](https://github.com/SDWebImage/SDWebImageWebPCoder/tree/b442fafefeee8d3f489e33e69e0bb9407deb4757), the minimum versions specified by the pinned plugin's Package.swift. Its **explicit subset module maps** reference original public dependency headers and the actual verified public compatibility ImageIO umbrella, not guessed headers or fake implementations. The genuine compatible CoreImage headers and three documented ImageIO metadata key declarations complete the compile subset. Positive module fixture generates a genuine iOS object; the negative fixture with an undeclared function fails. Artifacts [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52712804227/artifacts/18224592161) / [ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52712804227/artifacts/18224821830).

A caller may opt into `module-maps` for this type of source. The module maps are not complete CocoaPods or SPM module graphs, and the action does not build or link SDWebImage, libwebp, Apple's ImageIO, or CoreImage. This is not a real device encoding test.

### System, networking, Bluetooth and permissions

The [initial four-way survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52711173177) used actual pinned source; [measured follow-up](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52712209196) and [focused unresolved network/permission retest](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52712912855) report original selected source implementations (several are registration-only; see Bluetooth clarification below). Results per host are identical.

| Package/source | iOS initial → latest | macOS initial → latest |
|---|---:|---:|
| [battery_plus 7.1.2](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/battery_plus/battery_plus) | **1/1** | — |
| [package_info_plus 10.2.2](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/package_info_plus/package_info_plus) | 0/1 → **1/1** | **1/1** |
| [device_info_plus 13.3.0](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/device_info_plus/device_info_plus) | 0/1 → **1/1** | — |
| [network_info_plus 8.2.2](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/network_info_plus/network_info_plus) | 0/1 → **1/1** | — |
| [flutter_blue_plus_darwin](https://github.com/chipweinberger/flutter_blue_plus/tree/462e9c78a096b2dd732235a3dd28fbea28152c97/packages/flutter_blue_plus_darwin) | 0/1 → **1/1** | 0/1 → **1/1** |
| [permission_handler_apple](https://github.com/Baseflow/flutter-permission-handler/tree/e2326598065ec5d6d505fa113b7a33e13d982223/permission_handler_apple) | 0/1 → **1/1** | — |

The second batch reaches **6/6 selected iOS native sources** and **2/2 selected macOS native sources**, across independent verified runs. This is not a full count of each plugin's implementation; for network_info and permission_handler in particular, provider/strategy implementation files were not all selected. Real public CoreBluetooth header use on macOS, precise external Foundation/Bluetooth declarations, public network CF declarations and actual netinet headers, and actual permission strategy/util include directories account for the measured improvements. No app receipt, network information, radio or permission behavior was accessed or implemented. The macOS view still excludes UIKit.

Latest unchanged-code regression: [iOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52713251889) and [macOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52713251765) both passed on both Linux hosts after the precise public header metadata correction. The current quick-start pin is the subsequent tested diagnostic code revision, not the documentation-only branch head. Full Xcode builds remain authoritative.

## Further media and native FFI measurements

### macOS PhotosUI / AVAsset

The [focused independent media split-header probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52716267047) at `ed76483359c4d65cb1f84e9bc881df664270c2fc` compiled both previously unresolved original photo_manager macOS source files `PMPlugin.m` and `PMCacheContainer.m` on both Linux hosts. Combined with the earlier unchanged 8/10 selected macOS inputs, all ten selected original sources have now produced real macOS objects (**10/10 cumulative**, not an all-files plugin build; the remaining earlier iOS result stays 9/10, no altered source or invented SDK feature macros). The targeted profile declares the real public macOS NSView-based PHLivePhotoView and documented AVAsset CMTime duration APIs rather than importing the iOS UIKit-dependent umbrella. The positive public superclass/property fixture passed, and a deliberately nonexistent AVAsset method failed. The macOS view continues to exclude UIKit. See [public declaration provenance](compat/macos-appkit/README.md).

### Official generated libc++ headers — experimental macOS only

- [Initial four-way LLVM probe](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52714840081): the official CMake iOS platform checker correctly rejected this public compatibility directory because it is not an authentic iOS SDK. This limitation has not been circumvented. The macOS CMake path progressed to real runtime-header configuration.
- [Official macOS generated-header stage](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52716073305): exact upstream LLVM source `07d67299a15ce03b053736e2d31a668ee0576987`, real target compiler, official `generate-cxx-headers`, full generated public libc++ header trees retained with upstream license. The first consumer compile failed because two existing public compatibility headers independently define the same anonymous union `mbstate_t`. The exact duplicate was replaced by forwarding to its original public split header, retaining 128-byte size and 8-byte alignment (verified fixture, before/after hashes recorded); no C++ ABI, runtime or host STL fabricated.
- [Independent staged consumer](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52716714238): replayed the earlier generated public header artifacts without repeating CMake, SHA-256 archive check matched exact immutable artifacts [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52716073305/artifacts/18225562966), [ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52716073305/artifacts/18225473159). Both contain identical generated `__config_site` SHA-256 `b2390ef3fc9b74ee8aa730c0b612b00cddc9346208098b2a245500706805956d`. Real C++ `std::vector`, `std::string`, `std::optional` generated verified ARM64 macOS object (1/1), nonexistent vector method genuinely failed (0/1). This checks only compilation against the generated open-source headers, never linking a C++ runtime.
- [Independent modern C++20 and DSP survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52718167777): genuine `std::span` and language concept fixture passes C++20 on both Linux hosts; the same source fails C++17, verifying actual standard selection. Original C DSP source passes four target/host combinations below.
- [Shared locale dependency follow-up](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52718985232), implementation `75f8cefba25cc837b088509169c15b8a8c20ad09`: real `std::ostringstream`, `std::locale`, public `nl_langinfo_l`, exact BSD uint aliases/keys fixture plus **two actual previously failing FFI C++ sources** pass on both Linux hosts. The optional [macOS C++ public declaration supplement](compat/macos-cxx-public/README.md) provides only documented public locale and BSD type declarations, reuses the real public compatibility xlocale functions and the same generated libc++ header artifacts. It is not injected by default and has no runtime implementations. Artifacts [x64](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52718985232/artifacts/18228015321) / [ARM](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52718985232/artifacts/18226828627).

| Actual native FFI source (unchanged) | iOS x64/ARM hosts | macOS x64/ARM hosts |
|---|---:|---:|
| [FlutterRecorder 2.2.0](https://github.com/alnitak/flutter_recorder/tree/04c96b41dd52e04ef7ea2b3de44fefb0dd376425) original PFFFT C DSP engine `src/pffft/pffft.c` built by native assets hook | **1/1 per host** | **1/1 per host** |
| Same FlutterRecorder analyzer C++ source, actual atomics, chrono, algorithms | see later private Flutter GN C++ diagnostic (not system libc++) | **1/1 per host** |
| Same FlutterRecorder filter C++ source, actual bundled original SpeexDSP public headers | no iOS libc++ proof | 0/1 → **1/1 per host** |
| Same FlutterRecorder Apple-specific miniaudio Objective-C++ backend | untested with iOS libc++ | **0/1**; broad CoreMIDI, pthread and further genuine OS dependency coverage missing (targeted run [52717657377](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52717657377)) |
| [Flutter ZXing 5.0.0-beta.2](https://github.com/khoren93/flutter_zxing/tree/3450ea3a8b08b899ed6efc4683f48b930c6a971b), original C++20 native camera frame processor `native/fzx_camera.cpp` (not the complete ZXing engine) | no iOS libc++ proof | 0/1 → **1/1 per host** |

The action allows the caller to explicitly supply the generated public header include directory and the optional narrow public type supplement. The reference workflow downloads a trusted immutable prior artifact from this very repository and verifies its exact generated config; nothing from the host's Linux C++ library is used. No portable artifact availability guarantee beyond documented retention, no binary linking or Dart code-assets bundling test, no real device recording/decoding tested. The C++ artifact stage and consumer workflow are independent, to avoid repeated toolchain preparation when exploring source coverage.

## Image editing, native sharing and audio registration expansion

The [original source four-way survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52719826904), [focused exact public type retest](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52720472845) and [macOS final two selected editor sources](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52720670607) verified the following results. Counts identical for x64 and ARM64 Linux hosts.

| Original pinned package source selection | iOS initial → latest | macOS initial → latest |
|---|---:|---:|
| [FlutterCandies image_editor_common](https://github.com/fluttercandies/flutter_image_editor/tree/2d1d1943c4e38a2aea7c6823676c697baabe8e4c/image_editor_common), four selected registration/method-handler/conversion/merge files | 2/4 → **4/4** | 0/4 → **4/4** |
| [audio_session 0.2.4](https://github.com/ryanheise/audio_session/tree/e25943319f9b3792db65f8056c30bf956df2aa2c), original AudioSessionPlugin.m registration | **1/1** | **1/1** |
| audio_session actual iOS DarwinAudioSession.m implementation | **0/1** — broad missing AVAudioSession data source/channel/route and related APIs | — |
| [just_audio 0.10.6](https://github.com/ryanheise/just_audio/tree/454a24cac1c39442009f9e18ceccceac8e53d4a8/just_audio), original JustAudioPlugin.m registration only | 0/1 → **1/1** | 0/1 → **1/1** |
| [share_plus](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/share_plus/share_plus), original iOS FPPSharePlusPlugin.m | **1/1** | — |

The image-editor initial blocker is a measured declaration mismatch with [Apple's public libdispatch](https://github.com/apple-oss-distributions/libdispatch/blob/2361ffb78a76f7ee488cd052eb0bc5c767118bf9/dispatch/queue.h): its actual global-queue API returns the more specific `dispatch_queue_global_t`, whereas the original pinned public compatibility declaration used the broader `dispatch_queue_t`. Both types and actual protocol inheritance already existed. The prepared header correction changes only that declaration and records hashes, not type layout or runtime behavior. A real positive and deliberately incompatible base→global queue return negative fixture verify strict typing on **both targets and hosts**. The macOS [public text alignment documentation](https://developer.apple.com/documentation/appkit/nstextalignment/center) explicitly distinguishes ARM64 center=1/right=2 from x86_64 center=2/right=1; the narrow [AppKit declaration profile](compat/macos-appkit/README.md) preserves genuine ARM64 numeric values and the compiled fixture asserts them. Public ImageIO color-sharing key and actual selected initializer/color/font/paragraph declarations complete the measured image-editing source checks. The macOS media umbrella is an explicitly narrow public AVAsset/metadata delegate type subset, not a full replacement AVFoundation framework; no UIKit is brought back into macOS. iOS and macOS share the documented real metadata protocol hierarchy. No user image manipulation, system audio behavior, sharing or playback actually ran.

At that stage the independently verified quick-start code pin was `6700d3481c305cfaeb6c059a3b29f0eecf4a39bf`. [iOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52720331956), [iOS real Flutter umbrella](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52720358926), and [macOS target regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52720638413) passed on both hosts after the respective latest implementation changes. This is still compile-only; preserve authoritative Xcode builds.

## CoreLocation and original network providers (beyond registration)

- [geolocator_apple 2.5.0](https://github.com/Baseflow/flutter-geolocator/tree/5eab910b8109741db77ba21d1e0cabae7efe7ba5/geolocator_apple): the [four-way real source survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52720814557) passed **5/5 iOS** and **4/5 macOS** selected original registration, permission handler, geolocation handler, accuracy handler and location service stream source inputs, identical per Linux host. The sole macOS blocker was the missing public NSWorkspace type. The [focused original macOS registration retest](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52721076753) passed **1/1** on both hosts using its exact documented class and URL-opening method declaration, yielding **5/5 selected macOS objects cumulatively**. No location data, permission state, settings action or API runtime invoked.
- [network_info_plus 8.2.2](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/network_info_plus/network_info_plus): the earlier original registration (1/1) was expanded with four original [provider/model/C gateway inputs](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52721217610). FPPNetworkInfo.m model and FPPCaptiveNetworkInfoProvider.m passed both hosts. FPPHotspotNetworkInfoProvider.m initially lacked the public NEHotspotNetwork type; after adding its exact documented class/properties/completion declaration, the [targeted source retest](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52721623562) passed 1/1 on each host. Total **4/5 selected original iOS sources cumulatively** including original registration. The remaining real getgateway.c input imports a routing header that requires `sys/appleapiopts.h`; intentionally no fabricated or private/unstable routing macro expansion or fake kernel layout. This is compile-only and does not gather Wi-Fi network information or bypass the documented entitlements/permissions.

After the latest public declarations: [real ff_native_screenshot umbrella](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52721550525) green both hosts; [macOS regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52721045319) green both hosts; [UI service regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52721550404) still has the single expected original flutter_local_notifications type error, with all other selected service inputs verified as before. The independently tested pin at that stage was `175cf8aae7b0dc70c58c56317cb8308797f1b062`. Keep true Xcode CI authoritative.

## Native Keychain and historical Objective-C media implementations

Exact unchanged upstream source selection; counts per Linux host, not an entire current Swift/SPM plugin build.

| Original pinned source | iOS | macOS |
|---|---:|---:|
| [flutter_keychain 3.0.1](https://github.com/jeroentrappers/flutter_keychain/tree/b98ae39a604004042c7210c67a532a34ccad0efa), actual Keychain method implementation | **1/1** | — |
| Historical [image_picker_ios 0.8.13+11](https://github.com/flutter/packages/tree/312bdb53580680e9e547ead21fda6ea5531a8ea8/packages/image_picker/image_picker_ios), eight original ObjC sources | 4/8 → 7/8 → **8/8** | — |
| Historical [video_player_avfoundation 2.10.0](https://github.com/flutter/packages/tree/06ed8dedc108a11747181ca5ed5aa02ee7a7137c/packages/video_player/video_player_avfoundation), seven selected original ObjC native player, factory, frame, track, event and generated Pigeon files | 1/7 → 4/7 → **6/7** | 0/7 → 4/7 → 5/7 → **6/7** |

[Initial video survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52722871584), [initial picker and Keychain](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52723109709) and [focused genuine module import follow-up](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52723486016) provide the original file-level reports and diagnostics. The explicit profile-aware module map imports the actual verified Flutter/FlutterMacOS public umbrella and profile prelude **inside the module**, rather than replacing Flutter classes with fabricated stubs. Genuine codec module positive and deliberately nonexistent selector negative fixtures passed their respective expectations across both targets and hosts. The macOS wrapper excludes iOS UIKit and retains real macOS target objects. Source was unmodified. Later Swift migrations are not covered; this does not validate Swift, Keychain entitlements, image capture/Photos permissions, video playback or runtime/linking. [Focused remaining native factory/texture and picker main source](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52724607739) verified the last original picker source on both hosts using a PhotosUI split-header forwarder to the existing public PHPhotoLibrary declarations. Actual video AV factory passed both platforms and the actual texture source passed iOS: exact public AVPlayerItemVideoOutput class, documented retained buffer return, AVAsset loading API and AVPlayerItem composition declaration are included rather than bypassing errors. The remaining common video player source imports GLKit, absent from this compatibility profile. The [independent macOS texture retest](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52725601650) verified both real factory and texture source (2/2 each Linux host) after adding documented selected NSView.layer, AVPlayer.currentTime, AVPlayerLayer/CALayer public signatures and CACurrentMediaTime. The original iOS-origin QuartzCore umbrella imports UIKit, so it is not used on macOS. Positive genuine layer fixture produced an ARM64 Mach-O object; the nonexistent layer selector failed. Cumulatively 6/7 original video ObjC inputs passed on each target and Linux host. No runtime/link evidence; GLKit-dependent player source remains unresolved.

The media-stage independently verified quick-start code pin was `e4e3bdbe5d571124bff6293e6e18de65ebc1aa12`. [iOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52724286180), [iOS Flutter umbrella regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52724145804), and [macOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52725548668) pass; [macOS layer regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52725601650) ran at the same code with a subsequent workflow-only commit. The survey module map generator is optional, not a complete module graph. Keep genuine Xcode CI authoritative.

## Speech, keyboard visibility and StoreKit 1 fallback

Actual pinned unchanged native implementations; counts identical per x64 and ARM Linux host. The [initial four-way survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52726771713) and [focused remaining iOS StoreKit 1 inputs](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52727397955) report exact source counts and retain true compilation failures.

| Actual original source selection | iOS | macOS |
|---|---:|---:|
| [flutter_speech 2.0.1](https://github.com/jaumard/flutter_speech_recognition/tree/7e2c1da2527401c017fb3aa7833d9136d2156008), actual speech recognition method implementation | **1/1** | **0/1** missing public-compatible Speech framework |
| [flutter_keyboard_visibility 7.0.1](https://github.com/MisterJimson/flutter_keyboard_visibility/tree/69104018dfcca144eacc370fad2cb1c46bcaa1af), original iOS keyboard notification listener | **1/1** | — |
| [in_app_purchase_storekit 0.4.17+1](https://github.com/flutter/packages/tree/4e04e1c7bc18b165be7d0e7de8ae69375c854219/packages/in_app_purchase/in_app_purchase_storekit), six selected native ObjC StoreKit 1 fallback files (not Swift/StoreKit 2) | 2/6 → **6/6** | **1/6**, missing public-compatible StoreKit framework |

The iOS StoreKit 1 fallback's selected actual transaction cache, payment queue delegate, translator, payment queue handler, request handler and receipt manager source files have compiled cumulatively. The existing verified public iOS StoreKit compatibility umbrella is required. An optional workspace-relative include supplement at [compat/ios-storekit-public](compat/ios-storekit-public/StoreKit/StoreKit.h) forwards to that real header and adds only Apple's documented [SKPaymentQueueDelegate](https://developer.apple.com/documentation/storekit/skpaymentqueuedelegate?language=objc), [price consent method](https://developer.apple.com/documentation/storekit/skpaymentqueue/showpriceconsentifneeded()) and the public empty MacTypes option constant. Use the explicit genuine Flutter module map as shown in the focused workflow, not a fabricated module. The supplement is not in default profile paths; callers must explicitly supply it and the module map, and should treat it as experimental. Negative nonexistent Flutter selector tests fail correctly. No speech recordings, keyboard event data, receipts, payments, subscription consent, transactions or entitlements were accessed or exercised. No actual Swift/StoreKit 2, macOS Speech/StoreKit framework, link or runtime support is claimed.

### Bluetooth GATT coverage clarification

The previously verified [original FlutterBluePlusPlugin.m](https://github.com/chipweinberger/flutter_blue_plus/blob/462e9c78a096b2dd732235a3dd28fbea28152c97/packages/flutter_blue_plus_darwin/darwin/flutter_blue_plus_darwin/Sources/flutter_blue_plus_darwin/FlutterBluePlusPlugin.m) is the real 102 KB native implementation, not merely a registrar. It contains characteristic/descriptor read and write, notification subscription, discovery of services and characteristics, and native value/update/write callbacks. [Original four-job logs](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52712209196) show an actual verified platform Mach-O for this exact source in both iOS/macOS and both Linux host architecture combinations. It does not validate external Bluetooth hardware, radio APIs, runtime protocol behavior or data access.

## Deployment minimum and strict availability diagnostic lane

The action now accepts the optional `deployment-target` input and `strict-availability`. Deployment-stage independently tested code pin was `4d0eaf2c12c73d93709fff8c62534e35241031ad`. The shared-Foundation-stage independently tested code pin was `d9f11b34c9ce49ddbf95fffc5ee59cd6d796ffe5`. The Intel-stage independently tested code pin was `a52149724e98f6381ea3e7ab70d2dae113115130`. The simulator-stage independently tested code pin was `18f6969de18b51d83e7bc79270d925d8f0760d65`. Current independently tested code pin: `198b26c5fc01d82aa8e96c2f76bc870ebe6dc660`.

```yaml
- uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@198b26c5fc01d82aa8e96c2f76bc870ebe6dc660
  with:
    target-platform: ios
    deployment-target: '13.0'
    strict-availability: 'true'
    compatibility-profile: flutter-umbrella
    sources: ios/Classes/MyPlugin.m
```

- Default iOS remains 15.0; default ARM64 macOS remains 11.0. For explicit iOS minimum selection, the checker accepts canonical major.minor in its experimental 13.0–27.9 target range. This is a bounded compiler-target input, not a promise that every version exists or that those SDK headers are available. macOS accepts no different ARM64 minimum (10.15 is not an ARM64 target); the separate Intel opt-in is documented below. Invalid/malformed versions are rejected before downloads; no shell interpolation.
- `strict-availability` defaults to false, intentionally separate from the existing compile baseline. Opt in to actual Clang unguarded-availability diagnostics as errors. This can catch availability mistakes for declarations that have accurate public availability metadata; incomplete metadata means false negatives remain possible. The prepared target is used consistently, its exact compiler minimum macro is verified, and every generated object must have exactly one LC_BUILD_VERSION with the expected platform and minimum. Report includes target, minimum, strict selection and actual verified object metadata. Custom minimum target preparation uses a distinct target cache to preserve provenance.
- The [strict iOS 13 dual-host pilot](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52729349801) independently ran all six selected original StoreKit 1 fallback sources together; **6/6 passed on both hosts**. Compiler macro `130000`, each actual Mach-O minimum 13.0.0/platform 2, positive iOS 15.4 API guarded by @available and negative same API without the guard (actual unguarded-availability-new error) were asserted. Genuine Flutter codec positive/negative and invalid input checks passed their expectations. The dedicated workflow reruns on action/scripts/compatibility implementation changes, but not documentation-only changes.
- [Default iOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52729253120) and [default macOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52729253003) are both green at that deployment-stage pin. The pilot is a compile-only diagnostic signal, not evidence that future or past Apple SDK versions, linking, App Store transactions or runtime behavior are supported.

## Historical document picker and LocalAuthentication native implementations

The [four-way original source survey](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52729524490) measures historical, pre-Swift implementations with fixed upstream revisions. Later/current Swift implementations of these packages and the current `file_picker_darwin` are not within this native Objective-C action's coverage.

| Original source selection | iOS | macOS |
|---|---:|---:|
| Historical [file_selector_ios 0.5.2+1](https://github.com/flutter/packages/tree/898d5bc76fb5380033e69b5354344ec63a52db14/packages/file_selector/file_selector_ios), actual original document picker implementation FFSFileSelectorPlugin.m and generated Pigeon messages.g.m | **2/2** | — |
| Historical [local_auth_darwin 1.4.3](https://github.com/flutter/packages/tree/205c50f07ec79c357c305fe07f8456830c47f299/packages/local_auth/local_auth_darwin), actual original FLALocalAuthPlugin.m and generated Pigeon messages.g.m | 1/2 → **2/2** | **1/2** (bridge) |

Initial auth implementation errors: iOS missing the public Foundation `NS_SWIFT_DISABLE_ASYNC` macro, macOS missing a public-compatible LocalAuthentication framework. The [focused iOS auth retest](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52730019602) passed the unchanged real implementation on both Linux hosts after adding the actual Clang [swift_async(none) attribute](https://clang.llvm.org/docs/AttributeReference.html#swift-async) within the shared Foundation supplement, preserving the import exclusion attribute rather than defining it away. The positive attribute fixture also passed. A shared-header symlink editing regression was detected before any source compilation and corrected; the same shared header path is used and the strict iOS 13 pilot [retested green](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52729987459) (6/6 per host). The macOS LocalAuthentication implementation remains blocked. Both Linux hosts gave identical results. Compile-only, no documents, local authentication, biometric sensor, user identity or permission data was accessed or exercised. The genuine Flutter imported positive/negative tests passed expected behavior. Historical package versions are measured source targets, not recommendations to downgrade a dependency.

The [four-way shared Foundation default target/module regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52730109520) passed at the shared-Foundation-stage code pin (subsequent workflow-only commit): both actual target Mach-O minimums (iOS15.0/macOS11.0) with default strict mode false, genuine attribute/module positive, and nonexistent Flutter selector negative pass their assertions on both Linux hosts. The dedicated lane automatically triggers on shared compatibility or key action/compiler configuration changes, not on documentation edits. This is in addition to the strict iOS13 and local auth regressions above.

## Experimental Intel macOS 10.15 target

Use `target-architecture: x86_64` with `target-platform: macos`. The only measured Intel minimum is 10.15 (selected by default for this opt-in, or pass explicitly). There is no iOS Intel device or Intel simulator target. The ARM64 iOS Simulator is a separate optional compile variant described below. ARM64 macOS remains 11.0 and default iOS remains ARM64 15.0.

```yaml
- uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@198b26c5fc01d82aa8e96c2f76bc870ebe6dc660
  with:
    target-platform: macos
    target-architecture: x86_64
    deployment-target: '10.15'
    compatibility-profile: macos-appkit
    sources: macos/Classes/MyPlugin.m
```

The [Intel dual-host pilot](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52731345623) passed both x64 and ARM64 Linux hosts. Every successful source is a real thin **x86_64-apple-macos10.15** Mach-O MH_OBJECT, validated against CPU_TYPE_X86_64 (0x01000007), LC_BUILD_VERSION platform 1, minimum 10.15.0. The genuine compiler built-in `__x86_64__`, minimum macro 101500, pointer/CGFloat width, TargetConditionals and FlutterMacOS module are checked. The Intel prepared header view is target-specific and isolated from ARM64. Apple explicitly documents [NSTextAlignment center](https://developer.apple.com/documentation/appkit/nstextalignment/center) as 2 on Intel macOS versus 1 on ARM64, and [right](https://developer.apple.com/documentation/appkit/nstextalignment/right?language=objc) as 1 versus 2; actual compiler-target conditional and assertions preserve those values. The original iOS-origin public header view is still not an authentic macOS SDK.

| Selected unchanged upstream source | Intel macOS 10.15 (per Linux host) |
|---|---:|
| [photo_manager 3.13.0](https://github.com/fluttercandies/flutter_photo_manager/tree/464abb67dbc34eed4f343a84f3b8dc3de9f39c7a), PMConverter.m | **1/1** |
| [sqflite_darwin 2.4.6](https://pub.dev/packages/sqflite_darwin/versions/2.4.6), original SqflitePlugin.m and SqfliteDatabase.m (pinned verified pub archive) | **2/2** |

The real compiler-generated negative controls are ARM64 macOS11 object, x86_64 iOS simulator object (platform 7), and x86_64 macOS11 object. All must be rejected by the same production object verifier; the invalid Flutter selector also failed actual compilation. No modified Mach-O labels, no simulator-as-device claim, no linking, no actual image or SQLite behavior. Xcode validation is still authoritative for the target platform and minimum OS. Default [iOS self-test](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52730936622), [ARM64 macOS baseline](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52731020516), [joint default regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52731020453) and [strict iOS13 StoreKit1 six-file regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52731020509) passed after the implementation changes, preserving the default behavior. The Intel lane triggers on action/scripts/public macOS compatibility code, not documentation edits.

## Experimental ARM64 iOS Simulator compile target (not execution)

Use `target-environment: simulator` for compiling actual iOS-specific simulator condition branches. Keep the default `native` for an iPhoneOS device compile. The experimental ARM64 simulator minimum input accepts 15.0–27.9 canonical target version (the measured pilot uses 15.0; this range does not claim locally installed simulator SDK versions). The iPhoneOS default, its device-only deployment minimum range and the macOS targets are unchanged. An x86_64 iOS Simulator target and simulator variants on macOS are explicitly rejected.

```yaml
- uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@198b26c5fc01d82aa8e96c2f76bc870ebe6dc660
  with:
    target-platform: ios
    target-environment: simulator
    target-architecture: arm64
    deployment-target: '15.0'
    compatibility-profile: flutter-umbrella
    sources: ios/Classes/MyPlugin.m
```

[Actual dual Linux host simulator/device lane](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52733488297) passes. The real compiler target is `arm64-apple-ios15.0-simulator`; each verified simulator object is actually ARM64 MH_OBJECT, LC_BUILD_VERSION platform **7**, minimum 15.0.0, not platform 2. The genuine compiler `__is_target_environment(simulator)` is checked independently from the prepared public TargetConditionals macros; according to Apple's [platform conditional compilation guidance](https://developer.apple.com/documentation/xcode/running-code-on-a-specific-version), `TARGET_OS_SIMULATOR` and legacy `TARGET_IPHONE_SIMULATOR` reflect the simulator variant, while actual iOS/ARM64 macros remain true. The compatibility project's own `TARGET_OS_ISIM` remains 0. Simulator target preparation is isolated from the device target cache, and the report records variant and actual object identity.

| Original pinned selected source | ARM64 iOS Simulator 15.0 per host |
|---|---:|
| [device_info_plus 13.3.0](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/device_info_plus/device_info_plus), actual native DeviceInfo implementation | **1/1** |
| [battery_plus 7.1.2](https://github.com/fluttercommunity/plus_plugins/tree/907994b0e52c2c11ae2f2ccc08d0658e1c73dbaf/packages/battery_plus/battery_plus), actual native battery implementation | **1/1** |
| Historical [image_picker_ios 0.8.13+11](https://github.com/flutter/packages/tree/312bdb53580680e9e547ead21fda6ea5531a8ea8/packages/image_picker/image_picker_ios), original main ObjC image picker implementation | **1/1** |

The same unchanged DeviceInfo implementation separately compiled as iPhoneOS device platform 2 (1/1); its actual preprocessed `isDevicePhysical` expression is `__objc_no` on simulator, `__objc_yes` on device. A separate genuine same-source fixture proved the selected target produces mutually exclusive conditional symbols; a simulator-only negative compile guard failed while the exact same source passed the device lane. Compiler-generated genuine ARM64 device and simulator objects were reciprocally rejected by the production Mach-O checker, as were wrong x86_64 simulator and wrong minimum objects. Both Linux architectures passed every asserted identity check. No host device information, battery readings, image picker interaction, simulator process, simulator runtime, Swift environment or Apple system implementation was accessed, built or executed. The open-source compatibility header set is **not an authentic iPhoneSimulator SDK**; use Xcode/macOS to validate integration, availability against the actual SDK, linking, real simulator tests and device tests. Do not substitute these objects for final builds.

After adding this option, the default [iOS self-test](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52733312253), [ARM64 macOS self-test](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52733312224), [four-way default module regression](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52733312242), [Intel macOS](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52733312246) and [strict iOS13 StoreKit 1 six-file test](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52733312254) all pass. The simulator-stage stable action code pin was `18f6969de18b51d83e7bc79270d925d8f0760d65`.

## Experimental iPhoneOS C++ source diagnostic using Flutter's exact public GN header configuration

The official LLVM iOS CMake target still requires an authentic SDK and rejects the compatibility directory; this limitation is deliberately retained. This is a **separate opt-in diagnostic** using the genuine public configuration Flutter's own engine GN build selects. It is **not Apple system libc++**, not a normal Xcode/SwiftPM/CocoaPods C++ ABI guarantee, and must never be substituted for a production linked plugin binary.

- Flutter engine source [95122026668d749d712dbdb069255e7385e5029f](https://github.com/flutter/flutter/tree/95122026668d749d712dbdb069255e7385e5029f) contains its original [GN public config](https://github.com/flutter/flutter/blob/95122026668d749d712dbdb069255e7385e5029f/engine/src/flutter/build/secondary/flutter/third_party/libcxx/config/__config_site), Git blob `f5696925ff8a0b82b82b9ada99bf3c9009cef7bb`; SHA-256 `9285d3547253d6b2cf494f426b0a6879d9deb202afe86eeebfe40b16122da929`. The actual [engine runtime artifact](https://github.com/CaiJingLong/ios-ci-linux-lab/actions/runs/52717629266/artifacts/18225789384) was independently downloaded by the header stage and its exact recorded config file compared byte-for-byte with this public source; they match. No engine runtime object was repackaged.
- Flutter's real [libcxx BUILD.gn](https://github.com/flutter/flutter/blob/95122026668d749d712dbdb069255e7385e5029f/engine/src/flutter/build/secondary/flutter/third_party/libcxx/BUILD.gn) and [libcxxabi BUILD.gn](https://github.com/flutter/flutter/blob/95122026668d749d712dbdb069255e7385e5029f/engine/src/flutter/build/secondary/flutter/third_party/libcxxabi/BUILD.gn) expose `_LIBCPP_DISABLE_AVAILABILITY=1`, `-nostdinc++` and `-fvisibility=hidden`. The tracked config specifies private `std::__fl`, vendor libc++ availability annotations disabled, and the original [assertion handler header](https://github.com/flutter/flutter/blob/95122026668d749d712dbdb069255e7385e5029f/engine/src/flutter/build/secondary/flutter/third_party/libcxx/config/__assertion_handler) is exact Git blob `e76bd08b6ef8a399f0322e255ac9bf98fe16a134` (calls upstream verbose abort, not a fake handler). The exact public LLVM split libcxx `bd557f6f764d1e40b62528a13b124ce740624f8f` and libcxxabi `a4dda1589d37a7e4b4f7a81ebad01b1083f2e726` revisions are pinned in Flutter's DEPS. Each original header's Git blob and SHA-256 plus both licenses were verified and retained. No host libstdc++/libc++ and no Apple SDK or runtime binary is obtained.
- The independent [complete staged header-only artifact](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52734818071/artifacts/18233777618) has 2096 public input files (2089 libcxx include files, 3 libcxxabi include files, 2 licenses, 2 exact tracked Flutter config files). Inner tar SHA-256 `b0b18fd567ae668db2c593f5befccf1dc171d93a700becbe173436b5d6ac1825`, immutable GitHub ZIP SHA-256 `5f5fa39d7f74e00444d881679297d17616a36541eb5107b5885ba9908d7be698`. The consumer checks all file manifest hashes, exact config/assertion blobs and specified source revisions, records provenance and uses a **separate** prepared target cache. The identical public compatibility header `mbstate_t` duplicate is corrected only in this opted-in iOS target cache using the original public split header, verified size 128 and alignment 8. The two BSD aliases needed by original SpeexDSP are exact open XNU [u_int16_t](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/_types/_u_int16_t.h) and [u_int32_t](https://github.com/apple-oss-distributions/xnu/blob/f6217f891ac0bb64f3d375211650a4c1ff8ca1ea/bsd/sys/_types/_u_int32_t.h), independently checked 2/4 bytes. These are declaration corrections, not implementations.

[Actual independent dual-host consumer](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735189611) verifies true native ARM64 iPhoneOS **platform 2, min iOS15.0** objects: positive C++20 vector/string/atomic/optional fixture 1/1, genuine missing vector member negative 0/1, actual demangled symbols `std::__fl` exist and `std::__1::` absent, [FlutterRecorder 2.2.0](https://github.com/alnitak/flutter_recorder/tree/04c96b41dd52e04ef7ea2b3de44fefb0dd376425) original analyzer.cpp and filters.cpp with actual bundled iOS SpeexDSP headers **2/2**, [Flutter ZXing 5.0.0-beta.2](https://github.com/khoren93/flutter_zxing/tree/3450ea3a8b08b899ed6efc4683f48b930c6a971b) original native fzx_camera.cpp **1/1**, identical results per host. Earlier initial runs accurately failed because of a missing genuine config directory header and duplicate public C declarations; neither result was counted as a positive or bypassed by suppressing errors.

To reproduce the exact public header input from source, checkout this repository at [reproducible staging revision 917dea6c831f1b8c4400b6dd98568804d6236723](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/tree/917dea6c831f1b8c4400b6dd98568804d6236723), run its `scripts/prepare-flutter-gn-cxx-complete.py` from the plugin's workspace, and use the resulting directory:

```yaml
- uses: actions/checkout@d23441a48e516b6c34aea4fa41551a30e30af803
  with:
    repository: CaiJingLong/ios-ci-linux-flutter-plugin-check
    ref: 917dea6c831f1b8c4400b6dd98568804d6236723
    path: checker
    persist-credentials: false
- run: python3 checker/scripts/prepare-flutter-gn-cxx-complete.py
- uses: CaiJingLong/ios-ci-linux-flutter-plugin-check@198b26c5fc01d82aa8e96c2f76bc870ebe6dc660
  with:
    target-platform: ios
    cxx-standard: '20'
    cxx-flutter-gn-headers: gn-cxx-public
    sources: ios/Classes/MyPlugin.cpp
```

The option is deliberately constrained to exact native ARM64 iPhoneOS15.0; do not use it for simulator/macOS or assume other deployments work. It only affects selected C++/Objective-C++ inputs, no default compiler or normal header view changed. The private Flutter ABI and disabled vendor libc++ availability annotations limit this diagnostic; even if `strict-availability: true` is independently used for Apple APIs, **libc++ system availability and downstream binary compatibility are not verified**. Actual Apple SDK C++ compilation, linking, simulator/device runtime and deployment validation remain authoritative. Default [iOS](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735127899), [ARM64 macOS](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735127950), [Intel macOS](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735127844), [iOS Simulator](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735128089), [four-way default module](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735127920), and [strict iOS13 StoreKit1](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735128135) regression lanes all passed at stable action code pin `198b26c5fc01d82aa8e96c2f76bc870ebe6dc660`.

The [complete fresh-source reproducibility lane](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735502402) independently regenerated the entire 2096-file public header archive from pinned sources and produced **identical tar bytes** (SHA-256 `b0b18fd567ae668db2c593f5befccf1dc171d93a700becbe173436b5d6ac1825`) to the staged replay; its independent x64 and ARM Linux consumers again verified all three selected original C++ sources, the positive fixture and the actual compiler-error negative. New [fresh public header artifact](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735502402/artifacts/18234406734), [x64 report](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735502402/artifacts/18234462800), [ARM host report](https://github.com/CaiJingLong/ios-ci-linux-flutter-plugin-check/actions/runs/52735502402/artifacts/18233364539). The standalone full lane triggers only on relevant implementation inputs, not documentation changes; source-based preparation remains available when the staged artifact expires.
