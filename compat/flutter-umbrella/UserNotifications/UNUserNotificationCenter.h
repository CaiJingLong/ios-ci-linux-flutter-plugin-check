#ifndef IOS_PLUGIN_CHECK_PUBLIC_UNUSERNOTIFICATIONCENTER_H_
#define IOS_PLUGIN_CHECK_PUBLIC_UNUSERNOTIFICATIONCENTER_H_

// Opt-in, compile-only compatibility declarations independently expressed from
// the public Objective-C API. Not an Apple SDK header or implementation.
// See ../README.md for provenance and scope.
#if __has_include_next(<UserNotifications/UNUserNotificationCenter.h>)
#include_next <UserNotifications/UNUserNotificationCenter.h>
#else
#import <Foundation/Foundation.h>
NS_ASSUME_NONNULL_BEGIN

@class UNUserNotificationCenter, UNNotification, UNNotificationResponse;
typedef NS_OPTIONS(NSUInteger, UNNotificationPresentationOptions) {
    UNNotificationPresentationOptionBadge = 1UL << 0,
    UNNotificationPresentationOptionSound = 1UL << 1,
    UNNotificationPresentationOptionAlert = 1UL << 2,
    UNNotificationPresentationOptionList __attribute__((availability(ios,introduced=14.0))) = 1UL << 3,
    UNNotificationPresentationOptionBanner __attribute__((availability(ios,introduced=14.0))) = 1UL << 4,
};
static const UNNotificationPresentationOptions UNNotificationPresentationOptionNone = 0;

__attribute__((availability(ios,introduced=10.0)))
@protocol UNUserNotificationCenterDelegate <NSObject>
@optional
- (void)userNotificationCenter:(UNUserNotificationCenter *)center
       willPresentNotification:(UNNotification *)notification
         withCompletionHandler:(void (^)(UNNotificationPresentationOptions options))completionHandler;
- (void)userNotificationCenter:(UNUserNotificationCenter *)center
 didReceiveNotificationResponse:(UNNotificationResponse *)response
         withCompletionHandler:(void (^)(void))completionHandler;
- (void)userNotificationCenter:(UNUserNotificationCenter *)center
     openSettingsForNotification:(UNNotification * _Nullable)notification
 __attribute__((availability(ios,introduced=12.0)));
@end

NS_ASSUME_NONNULL_END
#endif
#endif
