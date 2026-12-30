#ifndef IOS_PLUGIN_CHECK_PUBLIC_IMAGE_SUPPLEMENT_H_
#define IOS_PLUGIN_CHECK_PUBLIC_IMAGE_SUPPLEMENT_H_
// The public compatibility SDK has genuine CoreImage declarations, but its
// UIKit umbrella does not import these transitively. Keep the original
// plugin source and imports unchanged.
#import <CoreImage/CIImage.h>
#import <CoreImage/CIContext.h>
#import <ImageIO/ImageIO.h>
// Apple-public ImageIO metadata keys; external declarations only.
#ifdef __cplusplus
extern "C" {
#endif
extern CFStringRef const kCGImagePropertyProfileName;
extern CFStringRef const kCGImagePropertyIsFloat;
extern CFStringRef const kCGImagePropertyIsIndexed;
extern CFStringRef const kCGImageDestinationOptimizeColorForSharing
 __attribute__((availability(ios,introduced=9.3)));
#ifdef __cplusplus
}
#endif
#endif
