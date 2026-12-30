#ifndef IOS_PLUGIN_CHECK_NARROW_MACOS_APPKIT_H_
#define IOS_PLUGIN_CHECK_NARROW_MACOS_APPKIT_H_
// A narrowly declared, compile-only PUBLIC AppKit API subset needed to read
// the genuine FlutterMacOS headers. NOT the AppKit framework or its ABI layout.
#if __has_include_next(<AppKit/AppKit.h>)
#include_next <AppKit/AppKit.h>
#else
#import <Foundation/Foundation.h>
NS_ASSUME_NONNULL_BEGIN
@class NSApplication, NSMenu, NSWindow, NSView, NSColor, CALayer;

// Actual documented public superclass chain, required so Clang can
// typecheck the unmodified FlutterViewController subclass declaration.
// Do not provide guessed ivars, methods, runtime or binary implementation.
@interface NSResponder : NSObject
@end
// Actual public NSView superclass; narrow type declaration, no view methods.
@interface NSView : NSResponder
@property(strong,nullable) CALayer *layer;
@end
// Public NSWorkspace class and selected URL-opening declaration only.
@interface NSWorkspace : NSObject
@property(class,readonly,strong) NSWorkspace *sharedWorkspace;
- (BOOL)openURL:(NSURL *)url;
@end
@interface NSViewController : NSResponder
@property(strong) NSView *view;
@end

// Actual documented public termination notification external symbol only.
FOUNDATION_EXPORT NSNotificationName NSApplicationWillTerminateNotification;

// Public optional lifecycle notifications used by Flutter's registrar API.
// This is an intentionally limited protocol declaration, not all AppKit APIs.
@protocol NSApplicationDelegate <NSObject>
@optional
- (void)applicationWillFinishLaunching:(NSNotification *)notification;
- (void)applicationDidFinishLaunching:(NSNotification *)notification;
- (void)applicationWillBecomeActive:(NSNotification *)notification;
- (void)applicationDidBecomeActive:(NSNotification *)notification;
- (void)applicationWillResignActive:(NSNotification *)notification;
- (void)applicationDidResignActive:(NSNotification *)notification;
- (void)applicationWillHide:(NSNotification *)notification;
- (void)applicationDidHide:(NSNotification *)notification;
- (void)applicationWillUnhide:(NSNotification *)notification;
- (void)applicationDidUnhide:(NSNotification *)notification;
- (void)applicationDidChangeScreenParameters:(NSNotification *)notification;
- (void)applicationDidChangeOcclusionState:(NSNotification *)notification;
- (void)application:(NSApplication *)application openURLs:(NSArray<NSURL *> *)urls;
- (void)applicationWillTerminate:(NSNotification *)notification;
@end
NS_ASSUME_NONNULL_END
#import <AppKit/PublicText.h>
#import <AppKit/NSImage.h>
#import <AppKit/NSBitmapImageRep.h>
#endif
#endif
