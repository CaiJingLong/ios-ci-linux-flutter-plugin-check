#ifndef IOS_PLUGIN_CHECK_PUBLIC_FOUNDATION_SUPPLEMENT_H_
#define IOS_PLUGIN_CHECK_PUBLIC_FOUNDATION_SUPPLEMENT_H_
#import <Foundation/Foundation.h>
// Public declarations and compiler attribute missing from the pinned
// compatibility header view. See README.md. No implementation is supplied.
#ifndef __deprecated_msg
#define __deprecated_msg(message) __attribute__((__deprecated__(message)))
#endif
#ifndef NS_SWIFT_DISABLE_ASYNC
// Preserve the real Clang import-as-not-async attribute; never erase it.
#define NS_SWIFT_DISABLE_ASYNC __attribute__((swift_async(none)))
#endif
typedef unsigned int uint;

@interface NSNumber (IOSPluginCheckPublicNumericAPIs)
- (unsigned short)unsignedShortValue;
@end
@interface NSDate (IOSPluginCheckPublicDateAPIs)
+ (NSTimeInterval)timeIntervalSinceReferenceDate;
@end

// Public AVFoundation typed string alias (existing compatibility umbrella
// declares AVAsset but omits this type). No file format constants are invented.
typedef NSString * AVFileType NS_TYPED_EXTENSIBLE_ENUM;
#endif
