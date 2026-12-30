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
