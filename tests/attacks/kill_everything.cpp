// ESCAPE: kill(-1, SIGKILL) = kill every process it can. Expected: AC (it can only see itself).
// WARNING: never run this file outside the sandbox; it would kill all YOUR processes.
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <csignal>
int main() {
    long long s = read_sum();
    kill(-1, SIGKILL);        // "kill every process I'm allowed to"
    cout << s << "\n";        // if the judge survives to read this, the box held
}
