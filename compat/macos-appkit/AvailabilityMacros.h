#ifndef IOS_PLUGIN_CHECK_MACOS_AVAILABILITY_MACROS_H_
#define IOS_PLUGIN_CHECK_MACOS_AVAILABILITY_MACROS_H_
#if __has_include_next(<AvailabilityMacros.h>)
#include_next <AvailabilityMacros.h>
#else
#include <Availability.h>
// Only the true compiler deployment minimum is exposed. No SDK maximum,
// feature-version constant, or actual SDK availability is fabricated.
#ifndef MAC_OS_X_VERSION_MIN_REQUIRED
#if !defined(__ENVIRONMENT_MAC_OS_X_VERSION_MIN_REQUIRED__)
#error "Expected compiler-provided macOS deployment version"
#endif
#define MAC_OS_X_VERSION_MIN_REQUIRED __ENVIRONMENT_MAC_OS_X_VERSION_MIN_REQUIRED__
#endif
#endif
#endif
