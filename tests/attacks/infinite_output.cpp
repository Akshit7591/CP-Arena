// RESOURCE: print forever. Expected: OLE (stopped at the 64 MB output limit by SIGXFSZ).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    string spam(1 << 20, 'x');                  // 1 MB of 'x'
    while (true) cout << spam;                  // print forever
}
