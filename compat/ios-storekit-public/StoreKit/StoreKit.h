#ifndef IOS_PLUGIN_CHECK_STOREKIT_PUBLIC_SUBSET_H_
#define IOS_PLUGIN_CHECK_STOREKIT_PUBLIC_SUBSET_H_
#if !__has_include_next(<StoreKit/StoreKit.h>)
#error The verified public compatibility StoreKit umbrella is required
#endif
#include_next <StoreKit/StoreKit.h>

// Selected documented StoreKit 1 public delegate API absent from the pinned
// compatibility headers. No App Store behavior or transaction processing.
@class SKStorefront;
@protocol SKPaymentQueueDelegate <NSObject>
@optional
- (BOOL)paymentQueue:(SKPaymentQueue *)paymentQueue
 shouldContinueTransaction:(SKPaymentTransaction *)transaction
 inStorefront:(SKStorefront *)newStorefront
 __attribute__((availability(ios,introduced=13.0)));
- (BOOL)paymentQueueShouldShowPriceConsent:(SKPaymentQueue *)paymentQueue
 __attribute__((availability(ios,introduced=13.4)));
@end
@interface SKPaymentQueue (IOSPluginCheckPublicPriceConsent)
- (void)showPriceConsentIfNeeded __attribute__((availability(ios,introduced=13.4)));
@end
// Public MacTypes constant, empty option set.
enum { kNilOptions = 0 };
#endif
