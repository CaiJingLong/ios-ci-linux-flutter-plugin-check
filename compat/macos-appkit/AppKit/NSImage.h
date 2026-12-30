#ifndef IOS_PLUGIN_CHECK_MACOS_NSIMAGE_H_
#define IOS_PLUGIN_CHECK_MACOS_NSIMAGE_H_
#if __has_include_next(<AppKit/NSImage.h>)
#include_next <AppKit/NSImage.h>
#else
#import <Foundation/Foundation.h>
// Actual documented public class and TIFFRepresentation property only.
@interface NSImage : NSObject
@property (nullable, readonly, copy) NSData *TIFFRepresentation;
@end
#endif
#endif
