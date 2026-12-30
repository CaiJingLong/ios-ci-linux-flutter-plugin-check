#import <Foundation/Foundation.h>
template <typename T> T twice(T x) { return x+x; }
NSNumber *fixture_objective_cpp(int x) { return @(twice(x)); }
