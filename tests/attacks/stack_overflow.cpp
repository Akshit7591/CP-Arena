// RESOURCE: 10 million recursive calls. Expected: MLE or RE (SIGSEGV), never AC.
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int deep(int n) {
    volatile char frame[1024];                 // 1 KB per call, can't be optimised away
    frame[0] = (char)n;
    if (n == 0) return frame[0];
    return deep(n - 1) + frame[0];
}
int main() {
    long long s = read_sum();
    cout << s + 0 * deep(10000000) << "\n";    // 10 million calls -> ~10 GB of stack
}
