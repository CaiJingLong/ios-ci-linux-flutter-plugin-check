#ifndef IOS_PLUGIN_CHECK_PUBLIC_UNUSERNOTIFICATIONCENTER_H_
#define IOS_PLUGIN_CHECK_PUBLIC_UNUSERNOTIFICATIONCENTER_H_

// The pinned public isim SDK has the actual protocol, enum and related class
// declarations in its umbrella header, not the split header Flutter imports.
// Forward to those original public declarations; never replicate them.
#if __has_include_next(<UserNotifications/UNUserNotificationCenter.h>)
#include_next <UserNotifications/UNUserNotificationCenter.h>
#else
#import <UserNotifications/UserNotifications.h>
#endif
#endif
