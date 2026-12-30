#ifndef IOS_PLUGIN_CHECK_PHOTOS_UI_SUPPORT_FORWARD_H_
#define IOS_PLUGIN_CHECK_PHOTOS_UI_SUPPORT_FORWARD_H_
#if __has_include_next(<PhotosUI/PHPhotoLibrary+PhotosUISupport.h>)
#include_next <PhotosUI/PHPhotoLibrary+PhotosUISupport.h>
#else
// The original pinned public compatibility PHPhotoLibrary header already
// declares both genuine public limited-picker selectors. Forward it; no
// duplicated class API or fabricated picker implementation.
#import <Photos/PHPhotoLibrary.h>
#endif
#endif
