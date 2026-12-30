#import <AppKit/NSBitmapImageRep.h>
NSString *fixture_hfs_name(OSType code) {
    return NSFileTypeForHFSTypeCode(code);
}
OSType fixture_hfs_type(NSString *name) {
    return NSHFSTypeCodeFromFileType(name);
}
NSBitmapImageRepPropertyKey fixture_image_key(void) {
    return NSImageCompressionFactor;
}
