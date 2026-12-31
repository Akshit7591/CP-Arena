// Generator for "Sum of N numbers".
// Usage: gen <max_n> <max_abs> <type> <seed>
//   type random: n is random in [1, max_n], each number is random in [-max_abs, max_abs]
//   type maxn:   n = max_n, each number is random in [-max_abs, max_abs]
//   type max:    n = max_n and every number = max_abs (the biggest possible sum)
// <seed> is never read. It only changes testlib's random choices.
#include "testlib.h"
#include <bits/stdc++.h>
using namespace std;

int main(int argc, char* argv[]) {
    registerGen(argc, argv, 1);
    string type = (argc == 5) ? argv[3] : "";
    if (type != "random" && type != "maxn" && type != "max") {
        cerr << "usage: gen <max_n> <max_abs> <random|maxn|max> <seed>\n";
        return 1;
    }
    int max_n = atoi(argv[1]);
    long long max_abs = atoll(argv[2]);

    int n = (type == "random") ? rnd.next(1, max_n) : max_n;
    cout << n << "\n";
    for (int i = 0; i < n; i++) {
        long long x = (type == "max") ? max_abs : rnd.next(-max_abs, max_abs);
        cout << x << (i + 1 < n ? " " : "\n");
    }
}