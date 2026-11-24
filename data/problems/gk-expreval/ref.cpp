#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<long long> a(n);
    for (int i = 0; i < n; i++) {
        cin >> a[i];
    }
    vector<int> b(max(0, n - 1));
    for (int i = 0; i < n - 1; i++) {
        cin >> b[i];
    }

    long long ans = 0;
    long long cur = a[0] % MOD;
    long long sign = 1;

    for (int i = 1; i < n; i++) {
        int op = b[i - 1];
        if (op == 2) {
            cur = (cur * (a[i] % MOD)) % MOD;
        } else {
            ans = (ans + sign * cur) % MOD;
            if (ans < 0) ans += MOD;
            cur = a[i] % MOD;
            sign = (op == 1 ? 1 : -1);
        }
    }

    ans = (ans + sign * cur) % MOD;
    if (ans < 0) ans += MOD;

    cout << ans << "\n";
    return 0;
}
