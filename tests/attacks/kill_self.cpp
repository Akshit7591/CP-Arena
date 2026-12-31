// ENDING: correct output, then raise(SIGKILL). Expected: RE (SIGKILL), NOT MLE (no memory problem).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <csignal>
int main() {
    cout << read_sum() << endl;
    raise(SIGKILL);           // killed, but NOT for memory
}
