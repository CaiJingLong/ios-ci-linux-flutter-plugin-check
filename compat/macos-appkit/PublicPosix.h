#ifndef IOS_PLUGIN_CHECK_MACOS_PUBLIC_POSIX_H_
#define IOS_PLUGIN_CHECK_MACOS_PUBLIC_POSIX_H_
#include <sys/select.h>
#include <sched.h>
#include <pthread.h>
// Public Darwin libpthread declarations; use original struct and pthread
// type definitions from the compatibility headers. No scheduling implementation.
#ifdef __cplusplus
extern "C" {
#endif
int sched_get_priority_min(int policy);
int sched_get_priority_max(int policy);
int pthread_attr_getschedparam(const pthread_attr_t *attr, struct sched_param *param);
int pthread_attr_setschedparam(pthread_attr_t *attr, const struct sched_param *param);
#ifdef __cplusplus
}
#endif
#ifndef PTHREAD_EXPLICIT_SCHED
#define PTHREAD_EXPLICIT_SCHED 2
#endif
#endif
