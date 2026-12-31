// RESOURCE: reserve 2 GB but never use it. Expected: AC (we count USED memory).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int a[500000000];             // reserves 2 GB but never touches it
int main() {
    a[5] = 1;
    cout << read_sum() << "\n";
}
