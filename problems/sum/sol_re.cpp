#include <bits/stdc++.h>
using namespace std;

int main() {
    int n;
    cin >> n;
    int *p = nullptr; *p = 5;
    long long sum = 0;
    for (int i = 0; i < n; i++) {
        long long x;
        cin >> x;
        sum += x;
    }
    cout << sum << "\n";
    return 0;
}
