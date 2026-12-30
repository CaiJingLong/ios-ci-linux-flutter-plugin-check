#ifndef IOS_PLUGIN_CHECK_AVASSET_FORWARD_H_
#define IOS_PLUGIN_CHECK_AVASSET_FORWARD_H_
// The actual compatibility umbrella has AVAsset declarations; the split
// header is absent. Prefer a real split header if it exists.
#if __has_include_next(<AVFoundation/AVAsset.h>)
#include_next <AVFoundation/AVAsset.h>
#else
#import <AVFoundation/AVFoundation.h>
#endif
#endif
