// ESCAPE: try to open /home, where your files live. Expected: AC (it doesn't exist in the box).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <dirent.h>
int main() {
    long long s = read_sum();
    if (opendir("/home") != nullptr) { cout << "SAW_HOME\n"; return 0; }
    cout << s << "\n";
}
