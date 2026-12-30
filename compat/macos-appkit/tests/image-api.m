#import <AppKit/NSImage.h>
#import <AppKit/NSBitmapImageRep.h>
_Static_assert(sizeof(NSBitmapImageFileType)==sizeof(NSUInteger), "public image enum ABI width");
_Static_assert(NSBitmapImageFileTypeJPEG==3 && NSBitmapImageFileTypePNG==4, "known public image type values");
NSData *fixture_macos_png(NSImage *image) {
    NSBitmapImageRep *rep=[NSBitmapImageRep imageRepWithData:image.TIFFRepresentation];
    return [rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}];
}
