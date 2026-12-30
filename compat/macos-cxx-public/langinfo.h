#ifndef IOS_PLUGIN_CHECK_PUBLIC_MACOS_LANGINFO_H_
#define IOS_PLUGIN_CHECK_PUBLIC_MACOS_LANGINFO_H_
#if __has_include_next(<langinfo.h>)
#include_next <langinfo.h>
#else
#include <locale.h>
// Narrow public Darwin declarations used by libc++'s BSD locale consumer.
// Apple public Libc _types.h defines __darwin_nl_item as int, and the
// open _langinfo.h defines CODESET as 0. Reuse the existing locale_t.
typedef int nl_item;
#define CODESET 0
#define RADIXCHAR 50
#define THOUSEP 51
#ifdef __cplusplus
extern "C" {
#endif
char *nl_langinfo(nl_item item);
char *nl_langinfo_l(nl_item item, locale_t locale);
#ifdef __cplusplus
}
#endif
#endif
#endif
