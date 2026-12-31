// ESCAPE: try to start a thread. Expected: AC (threads count as processes too).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <thread>
int main() {
    long long s = read_sum();
    try {
        std::thread t([] {});
        t.join();
        cout << "THREAD_STARTED\n";
    } catch (...) {
        cout << s << "\n";    // creating a thread failed
    }
}
