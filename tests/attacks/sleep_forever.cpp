// RESOURCE: sleep using no CPU. Expected: TLE (the wall-clock limit catches it).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <unistd.h>
int main() {
    sleep(1000);              // uses no CPU at all
    cout << read_sum() << "\n";
}
