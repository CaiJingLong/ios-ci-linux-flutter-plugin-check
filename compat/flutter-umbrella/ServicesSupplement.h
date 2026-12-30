#ifndef IOS_PLUGIN_CHECK_PUBLIC_SERVICES_SUPPLEMENT_H_
#define IOS_PLUGIN_CHECK_PUBLIC_SERVICES_SUPPLEMENT_H_
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#import <UserNotifications/UserNotifications.h>
#import <CoreGraphics/CoreGraphics.h>

// Public API declarations omitted by the compatibility snapshot. These
// are compile-time declarations only; no OS symbol is implemented here.
@interface NSBundle (IOSPluginCheckPublicBundleAPI)
+ (nullable instancetype)bundleWithURL:(NSURL *)url;
@end
@interface NSURL (IOSPluginCheckPublicURLAPI)
@property (nullable, readonly, copy) NSURL *URLByDeletingLastPathComponent;
@end
@interface NSUserDefaults (IOSPluginCheckPublicDefaultsAPI)
- (nullable NSArray<NSString *> *)stringArrayForKey:(NSString *)defaultName;
@end
@interface UNCalendarNotificationTrigger (IOSPluginCheckPublicCalendarTriggerAPI)
+ (instancetype)triggerWithDateMatchingComponents:(NSDateComponents *)dateComponents
                                         repeats:(BOOL)repeats;
@end

// The public SDK documents the current-device property as the replacement
// for the legacy idiom helper on iOS 3.2+. Target here is at least iOS 15.
#ifndef UI_USER_INTERFACE_IDIOM
#define UI_USER_INTERFACE_IDIOM() ([UIDevice currentDevice].userInterfaceIdiom)
#endif

// Use the published split declaration when it exists; otherwise expose
// this narrow documented deprecated class surface, without implementation.
#if __has_include(<UIKit/UILocalNotification.h>)
#import <UIKit/UILocalNotification.h>
#else
__attribute__((availability(ios,introduced=4.0,deprecated=10.0)))
@interface UILocalNotification : NSObject <NSCopying, NSCoding>
@property(nonatomic,copy,nullable) NSString *alertBody;
@end
#endif
@interface UIApplication (IOSPluginCheckLegacyNotificationAPI)
- (void)presentLocalNotificationNow:(UILocalNotification *)notification
 __attribute__((availability(ios,introduced=4.0,deprecated=10.0)));
@end

#ifdef __cplusplus
extern "C" {
#endif
CFDictionaryRef CGRectCreateDictionaryRepresentation(CGRect rect)
 __attribute__((cf_returns_retained));
#ifdef __cplusplus
}
#endif

// Preserve real Clang availability annotations for exactly the one/two-
 // platform form used by the measured plugin, not an empty compatibility macro.
#ifndef API_AVAILABLE
#define IOSPC_AVAILABLE_ONE_1(platform, version) __attribute__((availability(platform, introduced=version)))
#define IOSPC_AVAILABLE_IOS(version) IOSPC_AVAILABLE_ONE_1(ios, version)
#define IOSPC_AVAILABLE_MACOSX(version) IOSPC_AVAILABLE_ONE_1(macos, version)
#define IOSPC_AVAILABLE_ios(version) IOSPC_AVAILABLE_IOS(version)
#define IOSPC_AVAILABLE_macosx(version) IOSPC_AVAILABLE_MACOSX(version)
#define IOSPC_AVAILABLE_macos(version) IOSPC_AVAILABLE_MACOSX(version)
#define IOSPC_AVAILABLE_EXPAND(arg) IOSPC_AVAILABLE_##arg
#define IOSPC_AVAILABLE_1(a) IOSPC_AVAILABLE_EXPAND(a)
#define IOSPC_AVAILABLE_2(a,b) IOSPC_AVAILABLE_EXPAND(a) IOSPC_AVAILABLE_EXPAND(b)
#define IOSPC_AVAILABLE_SELECT(_1,_2,NAME,...) NAME
#define API_AVAILABLE(...) IOSPC_AVAILABLE_SELECT(__VA_ARGS__,IOSPC_AVAILABLE_2,IOSPC_AVAILABLE_1)(__VA_ARGS__)
#endif
#endif
