#ifndef IOS_PLUGIN_CHECK_PUBLIC_SERVICES_SUPPLEMENT_H_
#define IOS_PLUGIN_CHECK_PUBLIC_SERVICES_SUPPLEMENT_H_
#import <Foundation/Foundation.h>
#import <UIKit/UIKit.h>
#import <UserNotifications/UserNotifications.h>
#import <CoreGraphics/CoreGraphics.h>
#import <CoreBluetooth/CoreBluetooth.h>
#include <netinet/in.h> // existing public compatibility declaration of in_addr_t
#import <NetworkExtension/NetworkExtension.h>
// Public iOS current-network API declaration only. The OS entitlement and
// permissions are not exercised, bypassed, or implemented by this checker.
@interface NEHotspotNetwork : NSObject
@property(readonly,copy) NSString *SSID;
@property(readonly,copy) NSString *BSSID;
+ (void)fetchCurrentWithCompletionHandler:(void (^)(NEHotspotNetwork * _Nullable currentNetwork))completionHandler
 __attribute__((availability(ios,introduced=14.0)));
@end

// Public external Bluetooth state key; no value or implementation supplied.
FOUNDATION_EXPORT NSString * const CBCentralManagerRestoredStatePeripheralsKey;

// Public API declarations omitted by the compatibility snapshot. These
// are compile-time declarations only; no OS symbol is implemented here.
@interface NSBundle (IOSPluginCheckPublicBundleAPI)
+ (nullable instancetype)bundleWithURL:(NSURL *)url;
@property (nullable, readonly, copy) NSURL *appStoreReceiptURL
 __attribute__((availability(ios,introduced=7.0,deprecated=18.0)));
@end
@interface NSProcessInfo (IOSPluginCheckPublicProcessAPI)
@property (readonly, getter=isiOSAppOnVision) BOOL iOSAppOnVision
 __attribute__((availability(ios,introduced=26.1)));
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

// The pinned public isim Availability.h supports macos(...) but not the
// legacy Apple macosx(...) spelling. Preserve its genuine Clang attribute.
#if defined(__ISIM_AV_I_macos) && !defined(__ISIM_AV_I_macosx)
#define __ISIM_AV_I_macosx(v) __ISIM_AV_I_macos(v)
#endif
#endif
