#ifndef IOS_PLUGIN_CHECK_FLUTTER_UMBRELLA_PRELUDE_H_
#define IOS_PLUGIN_CHECK_FLUTTER_UMBRELLA_PRELUDE_H_
// Explicit opt-in public compatibility supplement. No implementation or fake
// object layout. The true framework headers and Flutter imports stay intact.
#import <UIKit/UIKit.h>
#import "FoundationSupplement.h"
#import <CoreVideo/CVPixelBuffer.h>
// Flutter's legacy application-life-cycle methods only reference pointers.
@class UIUserNotificationSettings, UILocalNotification;
#import "ServicesSupplement.h"
#import "ImageSupplement.h"
#import "../shared-public/PlayerMetadataDelegate.h"
#ifndef NS_EXTENSION_UNAVAILABLE_IOS
// Keep the application-extension availability restriction instead of swallowing it.
#define NS_EXTENSION_UNAVAILABLE_IOS(reason) \
  __attribute__((availability(ios_app_extension, unavailable, message=reason)))
#endif
#endif
