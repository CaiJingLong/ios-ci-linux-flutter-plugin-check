# Experimental public declaration/forwarding supplement for Flutter umbrella header

This opt-in profile fixes missing split and transitive public headers, plus a narrow set of declarations reached by unmodified pinned Flutter headers. It never supplies an Apple SDK, an OS/library implementation, Swift modules, or linking interfaces. Existing headers are preferred. Default checker does not enable the adapter. Every compilation records adapter header hashes in `report.json`. The downloaded toolchain and compatibility SDK remain unchanged; this overlay is a separate versioned compile input, not a cached SDK mutation.

## UserNotifications

The pinned public [isim v0.36.0 UserNotifications umbrella](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/Frameworks/UserNotifications/UserNotifications.h) already contains the genuine compatibility declarations for its delegate protocol and options. The split header `UserNotifications/UNUserNotificationCenter.h` was absent. Its forwarding adapter imports the existing umbrella unless a real split header exists.

The real fixture checks the public option width, values and the three documented selectors against:
- [Apple Objective-C protocol and methods](https://developer.apple.com/documentation/usernotifications/unusernotificationcenterdelegate?language=objc)
- [Apple public enum type](https://developer.apple.com/documentation/usernotifications/unnotificationpresentationoptions?language=objc)
- [Public objc2-user-notifications 0.3.2 binding source, numeric option bits](https://docs.rs/objc2-user-notifications/0.3.2/src/objc2_user_notifications/generated/UNUserNotificationCenter.rs.html)

There are no reimplemented notification classes, delegate callbacks, or notification behavior.

## Other measured missing prerequisites

- `CVPixelBufferRef`: import the actual [public compatibility CVPixelBuffer.h](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/Frameworks/CoreVideo/CVPixelBuffer.h) containing the existing CVImageBufferRef alias; no local typedef or allocation implementation.
- `sys/cdefs.h`: prefer existing header, otherwise forward to [isim's public _isim_cdefs.h](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/usr/include/_isim_cdefs.h). Its scope is only the declaration helpers implemented by that compatibility SDK, not the full Darwin SDK.
- `UIUserNotificationSettings` and `UILocalNotification`: public deprecated [UIKit types](https://developer.apple.com/documentation/uikit/uiusernotificationsettings?language=objc), [UILocalNotification](https://developer.apple.com/documentation/uikit/uilocalnotification?language=objc); forward-declare only these class names (no object layout, properties or methods) for Flutter protocol pointer arguments.
- `NS_EXTENSION_UNAVAILABLE_IOS`: retain the extension availability restriction using the Clang public availability attribute when the compatibility header does not already define the macro. See Apple's [app extension restrictions](https://developer.apple.com/library/archive/documentation/General/Conceptual/ExtensibilityPG/ExtensionOverview.html) and LLVM [Clang attributes](https://clang.llvm.org/docs/AttributeReference.html#availability). No empty macro.

## Public UIKit, Foundation and notification service declarations

The new `ServicesSupplement.h` supplies only measured public declarations. It does not implement OS behavior. The public iOS target is fixed at iOS 15.0: the legacy `UI_USER_INTERFACE_IDIOM()` macro forwards to the documented equivalent current-device property (valid from iOS 3.2 onward).

Sources:
- [UI_USER_INTERFACE_IDIOM](https://developer.apple.com/documentation/uikit/ui_user_interface_idiom%28%29?language=objc) and [UIDevice.userInterfaceIdiom](https://developer.apple.com/documentation/uikit/uidevice/userinterfaceidiom?language=objc).
- [NSBundle bundleWithURL:](https://developer.apple.com/documentation/foundation/bundle/init(url:)-a2t0?language=objc), [NSURL last path component](https://developer.apple.com/documentation/foundation/nsurl), [NSUserDefaults stringArrayForKey:](https://developer.apple.com/documentation/foundation/userdefaults/stringarray(forkey:)?language=objc).
- [UILocalNotification public class](https://developer.apple.com/documentation/uikit/uilocalnotification), [alertBody](https://developer.apple.com/documentation/uikit/uilocalnotification/alertbody?language=objc), [presentLocalNotificationNow:](https://developer.apple.com/documentation/uikit/uiapplication/presentlocalnotificationnow(_:)?language=objc). The deprecated availability remains present, not hidden.
- [UNCalendarNotificationTrigger factory](https://developer.apple.com/documentation/usernotifications/uncalendarnotificationtrigger/init(datematching:repeats:)?language=objc).
- [CGRectCreateDictionaryRepresentation](https://developer.apple.com/documentation/coregraphics/cgrectcreatedictionaryrepresentation(_:)?language=objc), C linkage and retained CF ownership.
- The actual [isim Availability.h](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/usr/include/Availability.h) implements availability attributes but omits the legacy `macosx(...)` spelling. Its alias forwards to the existing `macos(...)` implementation, preserving the Clang availability attribute rather than suppressing it.

No SDK-level macros are inflated; unknown availability or ABI remains a failure. See the actual service survey logs in the root README.

### Expanded system and image declarations

- [NSBundle.appStoreReceiptURL](https://developer.apple.com/documentation/foundation/bundle/appstorereceipturl?language=objc), [NSProcessInfo.isiOSAppOnVision](https://developer.apple.com/documentation/foundation/processinfo/isiosapponvision?language=objc), introduction **iOS 26.1** corroborated by [Microsoft's public binding](https://learn.microsoft.com/dotnet/api/foundation.nsprocessinfo.isiosapponvision). The latter retains the actual availability attribute.
- [CBCentralManagerRestoredStatePeripheralsKey](https://developer.apple.com/documentation/corebluetooth/cbcentralmanagerrestoredstateperipheralskey?language=objc) is a public NSString external declaration; no key value or peripheral behavior supplied. The actual public [CoreBluetooth umbrella](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/Frameworks/CoreBluetooth/CoreBluetooth.h) provides all other classes.
- [Apple's public configd source](https://github.com/apple-oss-distributions/configd/blob/585b7f2fca293f4642d21d15c5daf187f63c4796/SystemConfiguration.fproj/CaptiveNetwork.h) documents the public CaptiveNetwork names/types/ownership; the adapter contains only the public iOS declarations (not SPI or source implementation). The actual public [netinet/in.h](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/usr/include/netinet/in.h) provides `in_addr_t`; it is not redefined.
- The actual public [CIImage.h](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/Frameworks/CoreImage/CIImage.h) and [CIContext.h](https://github.com/kolabs-dev/isim/blob/v0.36.0/isim/sdk-src/Frameworks/CoreImage/CIContext.h) supply image APIs; the narrowly added external ImageIO key declarations are from Apple's [image properties reference](https://developer.apple.com/documentation/imageio/image-properties?language=objc). No constants' values, C++ layouts, image processing, or library implementation is supplied.

### Public compatibility snapshot metadata correction

The public compatibility SDK's `UIKit/UIWindowSceneExtras.h` declares the Objective-C `UIApplicationOpenNotificationSettingsURLString` introduced at 16.0. This precise declaration is corrected to 15.4 in the **prepared public compatibility header view** with before/after hashes, not in any Apple SDK. Evidence: [Apple public Objective-C reference](https://developer.apple.com/documentation/uikit/uiapplicationopennotificationsettingsurlstring?language=objc), [public .NET UIKit API difference](https://github.com/dotnet/macios/wiki/UIKit-iOS-xcode26.0-b1), [public cidre binding](https://docs.rs/cidre/latest/aarch64-apple-ios/src/cidre/ui/application.rs.html). The CI fixture at fixed iOS 15.0 verifies guarded and unguarded references using true Clang availability diagnostics. No availability suppression, deployment adjustment or hidden macro expansion occurs.

- The real public [ImageIO color-sharing metadata key](https://developer.apple.com/documentation/imageio/kcgimagedestinationoptimizecolorforsharing.md) is an external CFStringRef constant, iOS introduction 9.3. Only the declaration is supplied.
- Public [NEHotspotNetwork fetchCurrentWithCompletionHandler:](https://developer.apple.com/documentation/networkextension/nehotspotnetwork/fetchcurrent(completionhandler:)?language=objc), SSID/BSSID properties and nullable block parameter are public declarations. The API requires actual entitlements and appropriate system permissions; no network/SSID data is collected, no entitlement is altered, and no runtime or access workaround is provided. The original network provider source is compiled only. The unrelated C route parser still fails when it requires `sys/appleapiopts.h`; no private/unstable routing macros or fake OS structs supplied.
