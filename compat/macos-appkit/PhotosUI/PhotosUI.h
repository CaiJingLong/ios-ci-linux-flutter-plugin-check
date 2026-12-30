#ifndef IOS_PLUGIN_CHECK_MACOS_PHOTOS_UI_H_
#define IOS_PLUGIN_CHECK_MACOS_PHOTOS_UI_H_
// Public macOS PHLivePhotoView is an NSView, not UIView. This is only
// the documented narrow declaration subset; no photo API implementation.
#import <AppKit/AppKit.h>
@class PHLivePhoto;
__attribute__((availability(macos,introduced=10.12)))
@interface PHLivePhotoView : NSView
@property(nonatomic,strong,nullable) PHLivePhoto *livePhoto;
@end
#endif
