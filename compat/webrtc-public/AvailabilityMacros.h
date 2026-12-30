#ifndef IOS_PLUGIN_CHECK_PUBLIC_WEBRTC_AVAILABILITY_MACROS_H_
#define IOS_PLUGIN_CHECK_PUBLIC_WEBRTC_AVAILABILITY_MACROS_H_
#if __has_include_next(<AvailabilityMacros.h>)
#include_next <AvailabilityMacros.h>
#endif
// Exact modern Clang definitions from Apple's public XNU
// EXTERNAL_HEADERS/AvailabilityMacros.h. Retain deprecation diagnostics.
#ifndef DEPRECATED_ATTRIBUTE
#define DEPRECATED_ATTRIBUTE __attribute__((deprecated))
#endif
#ifndef DEPRECATED_MSG_ATTRIBUTE
#define DEPRECATED_MSG_ATTRIBUTE(s) __attribute__((deprecated(s)))
#endif
#endif
