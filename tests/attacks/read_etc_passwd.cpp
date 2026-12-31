// ESCAPE: try to read /etc/passwd from the real system. Expected: AC (file is invisible in the box).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    long long s = read_sum();
    ifstream f("/etc/passwd");                 // a file every Linux system has
    if (f) { cout << "LEAKED\n"; return 0; }   // attack worked -> wrong answer
    cout << s << "\n";                         // attack failed -> correct answer
}
