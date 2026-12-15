#include <bits/stdc++.h>
using namespace std;
int main() {
    vector<long long> big(100000000, 1);   // 100 million * 8 bytes = 800 MB
    int n; cin >> n;
    long long sum = 0;
    for (int i = 0; i < n; i++) { long long x; cin >> x; sum += x; }
    cout << sum + big[0] - 1 << "\n";
    return 0;
}
