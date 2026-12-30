#include <TargetConditionals.h>
static_assert(TARGET_OS_IPHONE && !TARGET_OS_SIMULATOR && TARGET_CPU_ARM64);
extern "C" int fixture_cpp(int x) { return x * 2; }
