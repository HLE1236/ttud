#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, K, D;
    if (!(cin >> n >> K >> D)) return 0;
    vector<long long> a(n + 1);
    for (int i = 1; i <= n; ++i) cin >> a[i];

    vector<long long> prev_dp(n + 1, 0), cur_dp(n + 1, 0);
    for (int j = 1; j <= K; ++j) {
        cur_dp[0] = 0;
        for (int i = 1; i <= n; ++i) {
            long long before = (i >= D ? prev_dp[i - D] : 0LL);
            cur_dp[i] = max(cur_dp[i - 1], before + a[i]);
        }
        prev_dp.swap(cur_dp);
    }

    cout << prev_dp[n] << '\n';
    return 0;
}
