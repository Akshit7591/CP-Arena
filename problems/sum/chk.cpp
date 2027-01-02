// Checker for "Sum of N numbers".
// Run as: chk <input> <contestant_output> <answer>
#include "testlib.h"
using namespace std;

int main(int argc, char* argv[]) {
    registerTestlibCmd(argc, argv);
    long long expected = ans.readLong();
    long long found = ouf.readLong();
    if (found != expected)
        quitf(_wa, "expected %lld, found %lld", expected, found);
    quitf(_ok, "the sum is %lld", found);
}
