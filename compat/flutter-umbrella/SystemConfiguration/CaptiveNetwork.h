#ifndef IOS_PLUGIN_CHECK_PUBLIC_CAPTIVE_NETWORK_H_
#define IOS_PLUGIN_CHECK_PUBLIC_CAPTIVE_NETWORK_H_
#if __has_include_next(<SystemConfiguration/CaptiveNetwork.h>)
#include_next <SystemConfiguration/CaptiveNetwork.h>
#else
#include <CoreFoundation/CoreFoundation.h>
#include <Availability.h>
// Public iOS declarations (Apple configd public source and API reference).
// Compile-only: no network information is read or supplied.
#ifdef __cplusplus
extern "C" {
#endif
CFArrayRef _Nullable CNCopySupportedInterfaces(void)
 __attribute__((cf_returns_retained)) API_AVAILABLE(ios(4.1));
CFDictionaryRef _Nullable CNCopyCurrentNetworkInfo(CFStringRef interfaceName)
 __attribute__((cf_returns_retained)) API_AVAILABLE(ios(4.1))
 __attribute__((deprecated("Use NEHotspotNetwork.fetchCurrentWithCompletionHandler:")));
extern const CFStringRef kCNNetworkInfoKeySSIDData API_AVAILABLE(ios(4.1));
extern const CFStringRef kCNNetworkInfoKeySSID API_AVAILABLE(ios(4.1));
extern const CFStringRef kCNNetworkInfoKeyBSSID API_AVAILABLE(ios(4.1));
#ifdef __cplusplus
}
#endif
#endif
#endif
