#include <bits/stdc++.h>
using namespace std;

const int MOD = 1000000007;
const int OFFSET = 50000;
const int SZ = 100001;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, B;
    if (!(cin >> n >> B)) return 0;
    vector<int> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    if (B < -OFFSET || B > OFFSET) {
        cout << 0 << '\n';
        return 0;
    }

    vector<int> dp(SZ, 0), ndp(SZ, 0);
    dp[a[0] + OFFSET] = 1;

    for (int i = 1; i < n; ++i) {
        fill(ndp.begin(), ndp.end(), 0);
        int x = a[i];
        for (int idx = 0; idx < SZ; ++idx) {
            int ways = dp[idx];
            if (!ways) continue;
            int p1 = idx + x;
            int p2 = idx - x;
            ndp[p1] += ways;
            if (ndp[p1] >= MOD) ndp[p1] -= MOD;
            ndp[p2] += ways;
            if (ndp[p2] >= MOD) ndp[p2] -= MOD;
        }
        dp.swap(ndp);
    }

    cout << dp[B + OFFSET] << '\n';
    return 0;
}
