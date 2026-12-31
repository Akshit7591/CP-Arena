// ENDING: print the answer to stderr instead of stdout. Expected: WA.
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    cerr << read_sum() << "\n";   // stderr is not the answer channel
}
