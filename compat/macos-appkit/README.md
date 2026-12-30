# Experimental macOS target declaration subset (opt-in)

The prepared public isim compatibility SDK originates as an **iOS simulator project**, not a macOS SDK. It has no AppKit framework headers. The checker creates a distinct macOS target header view with shared framework headers (excluding UIKit and other iOS-only framework directories), macOS TargetConditionals corrected and verified at preprocessing, and actual Clang `arm64-apple-macos11.0` output verified as `LC_BUILD_VERSION` platform 1. No native iOS binary is retagged.

This optional profile only provides the public declarations required to read the unmodified FlutterMacOS umbrella headers. Where actual headers are present they are preferred; missing framework functionality remains unsupported. These declarations are independently expressed from official public API declarations. They include the real documented NSResponder → NSViewController superclass chain (needed to parse FlutterViewController), its public `view` property, pointer-only forward declarations of AppKit classes, and a narrow NSApplicationDelegate lifecycle notification/protocol subset. No ivars, system runtime implementation, guessed methods, linker stubs or Xcode SDK are supplied. The profile hashes are recorded in each report. Any API outside the subset is not validated; the source may fail or differ from Xcode.

Official public sources:
- [NSResponder superclass](https://developer.apple.com/documentation/appkit/nsresponder?language=objc)
- [NSViewController superclass](https://developer.apple.com/documentation/appkit/nsviewcontroller?language=objc) and [view property](https://developer.apple.com/documentation/appkit/nsviewcontroller/view?language=objc)
- [NSApplicationDelegate protocol](https://developer.apple.com/documentation/appkit/nsapplicationdelegate?language=objc), [will finish launch](https://developer.apple.com/documentation/appkit/nsapplicationdelegate/applicationwillfinishlaunching(_:)?language=objc), [open URLs](https://developer.apple.com/documentation/appkit/nsapplicationdelegate/application(_:open:)?language=objc)
- [Actual public compatibility CVPixelBuffer type](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/Frameworks/CoreVideo/CVPixelBuffer.h) imported instead of duplicating it.

A successfully compiled source under this profile is only an early native source compatibility signal. Keep real macOS builds and runtime tests.
