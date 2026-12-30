#ifndef IOS_PLUGIN_CHECK_NARROW_MACOS_PRELUDE_H_
#define IOS_PLUGIN_CHECK_NARROW_MACOS_PRELUDE_H_
#import <CoreVideo/CVPixelBuffer.h>
#import "FoundationSupplement.h"
#import <MacTypes.h>
#import <CoreBluetooth/CoreBluetooth.h>
#include "PublicPosix.h"
FOUNDATION_EXPORT NSString * const CBCentralManagerRestoredStatePeripheralsKey;
// Real public macOS legacy Foundation functions; only external declarations.
FOUNDATION_EXPORT NSString *NSFileTypeForHFSTypeCode(OSType code);
FOUNDATION_EXPORT OSType NSHFSTypeCodeFromFileType(NSString *typeString);
#endif
