#ifndef IOS_PLUGIN_CHECK_NARROW_MACOS_PRELUDE_H_
#define IOS_PLUGIN_CHECK_NARROW_MACOS_PRELUDE_H_
#import <CoreVideo/CVPixelBuffer.h>
#import "FoundationSupplement.h"
#import <MacTypes.h>
// Real public macOS legacy Foundation functions; only external declarations.
extern NSString *NSFileTypeForHFSTypeCode(OSType code);
extern OSType NSHFSTypeCodeFromFileType(NSString *typeString);
#endif
