#include <TargetConditionals.h>
#if !TARGET_OS_OSX || TARGET_OS_IPHONE || TARGET_OS_IOS || TARGET_OS_SIMULATOR || !TARGET_CPU_ARM64
#error wrong macOS target identity
#endif
int fixture_macos_device(int x) { return x + 1; }
