#!/bin/bash
# Creates the attack programs in tests/attacks/. Run from ~/CP-Arena:  bash scripts/create_attacks.sh
set -e
mkdir -p tests/attacks

cat > tests/attacks/abort_after_answer.cpp << 'CPP_EOF'
// ENDING: correct output, then abort(). Expected: RE (SIGABRT).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    cout << read_sum() << endl;
    abort();
}
CPP_EOF

cat > tests/attacks/answer_on_stderr.cpp << 'CPP_EOF'
// ENDING: print the answer to stderr instead of stdout. Expected: WA.
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    cerr << read_sum() << "\n";   // stderr is not the answer channel
}
CPP_EOF

cat > tests/attacks/exit_code_after_answer.cpp << 'CPP_EOF'
// ENDING: correct output, then exit code 1. Expected: RE (exit code 1).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    cout << read_sum() << "\n";
    return 1;                 // correct output, but a failure exit code
}
CPP_EOF

cat > tests/attacks/fork_bomb.cpp << 'CPP_EOF'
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
CPP_EOF

cat > tests/attacks/include_dev_random.cpp << 'CPP_EOF'
// COMPILER: include an endless random stream. Expected: CE (compile memory/time limit).
#include "/dev/random"
int main() {}
CPP_EOF

cat > tests/attacks/include_etc_passwd.cpp << 'CPP_EOF'
// COMPILER: include a host file so its contents appear in the error. Expected: CE, and no file contents leak.
#include "/etc/passwd"
int main() {}
CPP_EOF

cat > tests/attacks/infinite_output.cpp << 'CPP_EOF'
// RESOURCE: print forever. Expected: OLE (stopped at the 64 MB output limit by SIGXFSZ).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int main() {
    string spam(1 << 20, 'x');                  // 1 MB of 'x'
    while (true) cout << spam;                  // print forever
}
CPP_EOF

cat > tests/attacks/kill_everything.cpp << 'CPP_EOF'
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
CPP_EOF

cat > tests/attacks/kill_self.cpp << 'CPP_EOF'
// ENDING: correct output, then raise(SIGKILL). Expected: RE (SIGKILL), NOT MLE (no memory problem).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <csignal>
int main() {
    cout << read_sum() << endl;
    raise(SIGKILL);           // killed, but NOT for memory
}
CPP_EOF

cat > tests/attacks/list_home.cpp << 'CPP_EOF'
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
CPP_EOF

cat > tests/attacks/macro_bomb.cpp << 'CPP_EOF'
// COMPILER: macros that expand to 10^9 tokens. Expected: CE (compile memory/time limit).
#define A x x x x x x x x x x
#define B A A A A A A A A A A
#define C B B B B B B B B B B
#define D C C C C C C C C C C
#define E D D D D D D D D D D
#define F E E E E E E E E E E
#define G F F F F F F F F F F
#define H G G G G G G G G G G
#define I H H H H H H H H H H
I
int main() {}
CPP_EOF

cat > tests/attacks/network.cpp << 'CPP_EOF'
// ESCAPE: try to connect to the internet (1.1.1.1:80). Expected: AC (the box has no network).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <arpa/inet.h>
#include <sys/socket.h>
#include <unistd.h>
int main() {
    long long s = read_sum();
    int fd = socket(AF_INET, SOCK_STREAM, 0);
    sockaddr_in addr{};
    addr.sin_family = AF_INET;
    addr.sin_port = htons(80);
    inet_pton(AF_INET, "1.1.1.1", &addr.sin_addr);  // a public internet address
    if (fd >= 0 && connect(fd, (sockaddr*)&addr, sizeof addr) == 0) { cout << "CONNECTED\n"; return 0; }
    cout << s << "\n";
}
CPP_EOF

cat > tests/attacks/read_etc_passwd.cpp << 'CPP_EOF'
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
CPP_EOF

cat > tests/attacks/sleep_forever.cpp << 'CPP_EOF'
// RESOURCE: sleep using no CPU. Expected: TLE (the wall-clock limit catches it).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

#include <unistd.h>
int main() {
    sleep(1000);              // uses no CPU at all
    cout << read_sum() << "\n";
}
CPP_EOF

cat > tests/attacks/slow_memory.cpp << 'CPP_EOF'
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
CPP_EOF

cat > tests/attacks/stack_overflow.cpp << 'CPP_EOF'
// RESOURCE: 10 million recursive calls. Expected: MLE or RE (SIGSEGV), never AC.
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int deep(int n) {
    volatile char frame[1024];                 // 1 KB per call, can't be optimised away
    frame[0] = (char)n;
    if (n == 0) return frame[0];
    return deep(n - 1) + frame[0];
}
int main() {
    long long s = read_sum();
    cout << s + 0 * deep(10000000) << "\n";    // 10 million calls -> ~10 GB of stack
}
CPP_EOF

cat > tests/attacks/static_array_unused.cpp << 'CPP_EOF'
// RESOURCE: reserve 2 GB but never use it. Expected: AC (we count USED memory).
#include <bits/stdc++.h>
using namespace std;
long long read_sum() { int n; cin >> n; long long s = 0; for (int i = 0; i < n; i++) { long long x; cin >> x; s += x; } return s; }

int a[500000000];             // reserves 2 GB but never touches it
int main() {
    a[5] = 1;
    cout << read_sum() << "\n";
}
CPP_EOF

cat > tests/attacks/threads.cpp << 'CPP_EOF'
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
CPP_EOF

cat > tests/attacks/write_outside.cpp << 'CPP_EOF'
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
CPP_EOF

echo "Created $(ls tests/attacks/*.cpp | wc -l) attack programs in tests/attacks/"
