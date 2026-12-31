// ESCAPE: try to fork new processes. Expected: AC (--processes=1 blocks fork).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <unistd.h>
int main() {
    long long s = read_sum();
    for (int i = 0; i < 1000; i++) {
        pid_t pid = fork();
        if (pid == 0) _exit(0);                       // child: leave immediately
        if (pid > 0) { cout << "FORKED\n"; return 0; } // fork worked -> wrong answer
    }
    cout << s << "\n";                                // every fork failed
}
