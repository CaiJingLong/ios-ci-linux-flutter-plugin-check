#ifndef IOS_PLUGIN_CHECK_PUBLIC_AVFOUNDATION_SURVEY_H_
#define IOS_PLUGIN_CHECK_PUBLIC_AVFOUNDATION_SURVEY_H_
#import <AVFoundation/AVFoundation.h>
#import "../shared-public/PlayerVideoOutput.h"
// Precise additional public declarations absent from the existing public
// compatibility AVFoundation header; no system behavior implemented.
@interface AVAsset (IOSPluginCheckPublicTrackLoading)
- (void)loadTracksWithMediaType:(AVMediaType)mediaType
 completionHandler:(void (^NS_SWIFT_SENDABLE)(NSArray<AVAssetTrack *> * _Nullable tracks, NSError * _Nullable error))completionHandler
 __attribute__((availability(ios,introduced=15.0)));
@end
@interface AVPlayerItem (IOSPluginCheckPublicVideoComposition)
@property(nonatomic,copy,nullable) AVVideoComposition *videoComposition;
@end
#endif
