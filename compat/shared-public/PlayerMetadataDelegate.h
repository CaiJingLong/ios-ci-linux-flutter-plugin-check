#ifndef IOS_PLUGIN_CHECK_PUBLIC_PLAYER_METADATA_DELEGATE_H_
#define IOS_PLUGIN_CHECK_PUBLIC_PLAYER_METADATA_DELEGATE_H_
#import <Foundation/Foundation.h>
@class AVPlayerItemOutput, AVPlayerItemMetadataOutput, AVTimedMetadataGroup, AVPlayerItemTrack;
@class AVQueuePlayer;
// Actual public delegate hierarchy and documented optional methods.
// No player object, metadata delivery implementation, or runtime exists here.
@protocol AVPlayerItemOutputPushDelegate <NSObject>
@optional
- (void)outputSequenceWasFlushed:(AVPlayerItemOutput *)output;
@end
@protocol AVPlayerItemMetadataOutputPushDelegate <AVPlayerItemOutputPushDelegate>
@optional
- (void)metadataOutput:(AVPlayerItemMetadataOutput *)output
 didOutputTimedMetadataGroups:(NSArray<AVTimedMetadataGroup *> *)groups
          fromPlayerItemTrack:(nullable AVPlayerItemTrack *)track;
@end
#endif
