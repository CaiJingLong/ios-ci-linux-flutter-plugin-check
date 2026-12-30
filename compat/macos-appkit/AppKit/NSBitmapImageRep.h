#ifndef IOS_PLUGIN_CHECK_MACOS_NSBITMAPIMAGEREP_H_
#define IOS_PLUGIN_CHECK_MACOS_NSBITMAPIMAGEREP_H_
#if __has_include_next(<AppKit/NSBitmapImageRep.h>)
#include_next <AppKit/NSBitmapImageRep.h>
#else
#import <Foundation/Foundation.h>
#import <CoreGraphics/CGImage.h>
NS_ASSUME_NONNULL_BEGIN
// Actual documented public NSUInteger enumeration and known option values.
typedef NS_ENUM(NSUInteger, NSBitmapImageFileType) {
    NSBitmapImageFileTypeTIFF = 0,
    NSBitmapImageFileTypeBMP = 1,
    NSBitmapImageFileTypeGIF = 2,
    NSBitmapImageFileTypeJPEG = 3,
    NSBitmapImageFileTypePNG = 4,
    NSBitmapImageFileTypeJPEG2000 = 5,
};
typedef NSString *NSBitmapImageRepPropertyKey NS_TYPED_EXTENSIBLE_ENUM;
FOUNDATION_EXPORT NSBitmapImageRepPropertyKey const NSImageCompressionFactor;
@interface NSImageRep : NSObject
@end
@interface NSBitmapImageRep : NSImageRep
- (instancetype)initWithCGImage:(CGImageRef)cgImage;
+ (nullable instancetype)imageRepWithData:(NSData *)bitmapData;
- (nullable NSData *)representationUsingType:(NSBitmapImageFileType)storageType
                                  properties:(NSDictionary<NSBitmapImageRepPropertyKey, id> *)properties;
@end
NS_ASSUME_NONNULL_END
#endif
#endif
