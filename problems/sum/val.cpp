// Validator for "Sum of N numbers".
// Format:      line 1: n      line 2: a_1 a_2 ... a_n (single spaces)
// Constraints: 1 <= n <= 200000,  -10^9 <= a_i <= 10^9
#include "testlib.h"
using namespace std;

int main(int argc, char* argv[]) {
    registerValidation(argc, argv);
    int n = inf.readInt(1, 200000, "n");
    inf.readEoln();
    for (int i = 0; i < n; i++) {
        inf.readLong(-1000000000LL, 1000000000LL, "a_i");
        if (i + 1 < n) inf.readSpace();
    }
    inf.readEoln();
    inf.readEof();
}
