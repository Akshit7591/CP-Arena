// ENDING: correct output, then abort(). Expected: RE (SIGABRT).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    cout << read_sum() << endl;
    abort();
}
