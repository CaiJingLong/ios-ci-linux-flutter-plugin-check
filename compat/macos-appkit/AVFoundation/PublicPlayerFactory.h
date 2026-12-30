#ifndef IOS_PLUGIN_CHECK_MACOS_PUBLIC_PLAYER_FACTORY_H_
#define IOS_PLUGIN_CHECK_MACOS_PUBLIC_PLAYER_FACTORY_H_
#import <Foundation/Foundation.h>
#import <AVFoundation/AVAsset.h>
#import "../../shared-public/PlayerVideoOutput.h"
// The narrow macOS AVFoundation view is not the real SDK. Express only
// the verified public media factory API types and selected methods.
@class AVAssetTrack, AVVideoComposition, AVPlayerItem;
typedef NSString * AVMediaType NS_TYPED_EXTENSIBLE_ENUM;
typedef NS_ENUM(NSInteger, AVKeyValueStatus) {
  AVKeyValueStatusUnknown = 0,
  AVKeyValueStatusLoading = 1,
  AVKeyValueStatusLoaded = 2,
  AVKeyValueStatusFailed = 3,
  AVKeyValueStatusCancelled = 4,
};
@interface AVAsset (IOSPluginCheckPublicFactoryAPI)
- (AVKeyValueStatus)statusOfValueForKey:(NSString *)key error:(NSError * _Nullable * _Nullable)outError;
- (void)loadValuesAsynchronouslyForKeys:(NSArray<NSString *> *)keys
                     completionHandler:(nullable void (^NS_SWIFT_SENDABLE)(void))handler;
- (NSArray<AVAssetTrack *> *)tracksWithMediaType:(AVMediaType)mediaType
 __attribute__((availability(macos,introduced=10.7,deprecated=15.0)));
- (void)loadTracksWithMediaType:(AVMediaType)mediaType
 completionHandler:(void (^NS_SWIFT_SENDABLE)(NSArray<AVAssetTrack *> * _Nullable tracks, NSError * _Nullable error))completionHandler
 __attribute__((availability(macos,introduced=12.0)));
@end
@interface AVURLAsset : AVAsset
+ (instancetype)URLAssetWithURL:(NSURL *)URL options:(nullable NSDictionary<NSString *, id> *)options;
@end
@interface AVPlayerItem : NSObject
@property(nonatomic,readonly) AVAsset *asset;
@property(nonatomic,copy,nullable) AVVideoComposition *videoComposition;
+ (instancetype)playerItemWithAsset:(AVAsset *)asset;
@end
@interface AVPlayer : NSObject
- (CMTime)currentTime;
+ (instancetype)playerWithPlayerItem:(nullable AVPlayerItem *)item;
@end
// Public AVPlayerLayer inherits CALayer. This subset is declaration-only.
// The existing iOS-origin QuartzCore umbrella imports UIKit; never use it
// for macOS. These selected documented public signatures have no implementation.
@interface CALayer : NSObject
- (void)addSublayer:(CALayer *)layer;
- (void)removeFromSuperlayer;
@end
FOUNDATION_EXPORT CFTimeInterval CACurrentMediaTime(void);
@interface AVPlayerLayer : CALayer
+ (instancetype)playerLayerWithPlayer:(AVPlayer *)player;
@end
#endif
