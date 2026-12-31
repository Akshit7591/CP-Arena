// ENDING: correct output, then exit code 1. Expected: RE (exit code 1).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    cout << read_sum() << "\n";
    return 1;                 // correct output, but a failure exit code
}
