#ifndef IOS_PLUGIN_CHECK_NARROW_MACOS_COCOA_H_
#define IOS_PLUGIN_CHECK_NARROW_MACOS_COCOA_H_
#if __has_include_next(<Cocoa/Cocoa.h>)
#include_next <Cocoa/Cocoa.h>
#else
#import <Foundation/Foundation.h>
#import <AppKit/AppKit.h>
#endif
#endif
