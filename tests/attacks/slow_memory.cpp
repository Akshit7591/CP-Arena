// RESOURCE: eat memory 1 MB at a time. Expected: MLE (cgroup OOM kill).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    vector<char*> blocks;
    for (int i = 0; i < 1024; i++) {           // up to 1 GB, 1 MB at a time
        char* p = new char[1 << 20];
        memset(p, 1, 1 << 20);                 // touch it, so it's really used
        blocks.push_back(p);
    }
    cout << read_sum() << "\n";
}
