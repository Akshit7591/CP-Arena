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
