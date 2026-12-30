#ifndef IOS_PLUGIN_CHECK_MACOS_PUBLIC_TEXT_H_
#define IOS_PLUGIN_CHECK_MACOS_PUBLIC_TEXT_H_
#import <Foundation/Foundation.h>
#import <CoreGraphics/CoreGraphics.h>
@class NSBezierPath;
@interface NSFont : NSObject
+ (nullable NSFont *)fontWithName:(NSString *)fontName size:(CGFloat)fontSize;
@end
@interface NSColor : NSObject
+ (NSColor *)colorWithRed:(CGFloat)red green:(CGFloat)green blue:(CGFloat)blue alpha:(CGFloat)alpha;
@end
// Apple explicitly documents arm64 center=1/right=2, unlike x86_64
// macOS center=2/right=1. This checker currently targets ARM64 only.
#if !defined(__aarch64__) || !defined(__APPLE__)
#error "Expected actual ARM64 Darwin target for text declaration subset"
#endif
typedef NS_ENUM(NSInteger, NSTextAlignment) {
  NSTextAlignmentLeft = 0,
  NSTextAlignmentCenter = 1,
  NSTextAlignmentRight = 2,
  NSTextAlignmentJustified = 3,
  NSTextAlignmentNatural = 4,
};
@interface NSParagraphStyle : NSObject
@property(readonly) NSTextAlignment alignment;
@end
@interface NSMutableParagraphStyle : NSParagraphStyle
@property NSTextAlignment alignment;
@end
#endif
