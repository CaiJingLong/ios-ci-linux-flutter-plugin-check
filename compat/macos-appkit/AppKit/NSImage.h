#ifndef IOS_PLUGIN_CHECK_MACOS_NSIMAGE_H_
#define IOS_PLUGIN_CHECK_MACOS_NSIMAGE_H_
#if __has_include_next(<AppKit/NSImage.h>)
#include_next <AppKit/NSImage.h>
#else
#import <Foundation/Foundation.h>
// Public CoreImage type used as a pointer by AppKit image consumers.
@class CIImage;
// Actual documented public class, selected initializers and TIFFRepresentation property.
@interface NSImage : NSObject
- (nullable instancetype)initWithContentsOfFile:(NSString *)fileName;
- (nullable instancetype)initWithData:(NSData *)data;
@property (nullable, readonly, copy) NSData *TIFFRepresentation;
@end
#endif
#endif
