#include <TargetConditionals.h>
#if !TARGET_OS_IPHONE || TARGET_OS_SIMULATOR || !TARGET_CPU_ARM64
#error wrong device preprocessor identity
#endif
int fixture_add(int a, int b) { return a+b; }
