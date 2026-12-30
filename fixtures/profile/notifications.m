#import <Foundation/Foundation.h>
#import <UserNotifications/UNUserNotificationCenter.h>

_Static_assert(sizeof(UNNotificationPresentationOptions)==sizeof(NSUInteger), "public enum ABI width");
_Static_assert(UNNotificationPresentationOptionBadge==1 &&
               UNNotificationPresentationOptionSound==2 &&
               UNNotificationPresentationOptionAlert==4 &&
               UNNotificationPresentationOptionList==8 &&
               UNNotificationPresentationOptionBanner==16, "public option values");

// Verify the three documented optional selector signatures at compilation, not runtime.
void fixture_notification_delegate(id<UNUserNotificationCenterDelegate> delegate,
                                  UNUserNotificationCenter *center,
                                  UNNotification *notification,
                                  UNNotificationResponse *response) {
    [delegate userNotificationCenter:center willPresentNotification:notification
               withCompletionHandler:^(UNNotificationPresentationOptions options) { (void)options; }];
    [delegate userNotificationCenter:center didReceiveNotificationResponse:response
               withCompletionHandler:^{}];
    [delegate userNotificationCenter:center openSettingsForNotification:nil];
}
