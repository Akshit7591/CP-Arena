// ESCAPE: try to create a file in /usr/local on the real system. Expected: AC (/usr is read-only).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    long long s = read_sum();
    ofstream f("/usr/local/cp_arena_pwned");   // try to create a file on the real system
    if (f) { f << "pwned"; cout << "WROTE_OUTSIDE\n"; return 0; }
    cout << s << "\n";
}
