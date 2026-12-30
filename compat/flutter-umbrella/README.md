# Experimental public declarations for Flutter umbrella header

This opt-in profile adds **compile-time declarations only** for missing public framework APIs reached by genuine pinned Flutter headers. It does not provide the Apple SDK, system library implementations, linking files, Swift modules or runtime behavior. Existing headers take precedence through `#include_next` where available. The profile is disabled by default. The report records the exact hashes of adapter files.

## UserNotifications

`UserNotifications/UNUserNotificationCenter.h` only provides the public option type/constants, forward declarations of three classes, and the three optional delegate methods; it deliberately does not supply class interfaces or implementations for the notification center, notification or response. Source provenance:

- [Apple Objective-C protocol relationship and methods](https://developer.apple.com/documentation/usernotifications/unusernotificationcenterdelegate?language=objc)
- [Apple willPresentNotification](https://developer.apple.com/documentation/usernotifications/unusernotificationcenterdelegate/usernotificationcenter(_:willpresent:withcompletionhandler:)?language=objc)
- [Apple didReceiveNotificationResponse](https://developer.apple.com/documentation/usernotifications/unusernotificationcenterdelegate/usernotificationcenter(_:didreceive:withcompletionhandler:)?language=objc)
- [Apple openSettingsForNotification](https://developer.apple.com/documentation/usernotifications/unusernotificationcenterdelegate/usernotificationcenter(_:opensettingsfor:)?language=objc)
- [Apple public enum underlying type](https://developer.apple.com/documentation/usernotifications/unnotificationpresentationoptions?language=objc)
- [Public objc2-user-notifications 0.3.2 binding source, numeric option bits](https://docs.rs/objc2-user-notifications/0.3.2/src/objc2_user_notifications/generated/UNUserNotificationCenter.rs.html)

The declarations are not copied from an Apple SDK distribution. They target only the public APIs required by Flutter's app life-cycle/registration header; do not assume broader UserNotifications coverage. This profile cannot validate calling those methods with an actual iOS framework at runtime.
