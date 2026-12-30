#ifndef IOS_PLUGIN_CHECK_COMPAT_SYS_CDEFS_H_
#define IOS_PLUGIN_CHECK_COMPAT_SYS_CDEFS_H_
// Forward to the pinned, self-authored public compatibility SDK C helpers.
// This is not a substitute for the full Darwin cdefs.h surface.
#if __has_include_next(<sys/cdefs.h>)
#include_next <sys/cdefs.h>
#else
#include <_isim_cdefs.h>
#endif
#endif
