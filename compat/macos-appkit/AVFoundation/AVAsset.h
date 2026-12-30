#ifndef IOS_PLUGIN_CHECK_MACOS_AVASSET_H_
#define IOS_PLUGIN_CHECK_MACOS_AVASSET_H_
// The public compatibility umbrella imports iOS UIKit. Do not expose it
// in macOS target view. This is a narrow documented public AVAsset subset,
// not a full AVFoundation replacement or an implementation.
#if __has_include_next(<AVFoundation/AVAsset.h>)
#include_next <AVFoundation/AVAsset.h>
#else
#import <Foundation/Foundation.h>
#import <CoreMedia/CMTime.h>
__attribute__((availability(macos,introduced=10.7)))
@interface AVAsset : NSObject
@property(nonatomic,readonly) CMTime duration
 __attribute__((availability(macos,introduced=10.7,deprecated=13.0)));
@end
#endif
#endif
