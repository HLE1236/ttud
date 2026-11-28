#include <bits/stdc++.h>
using namespace std;

const int MOD = 1000000007;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int M, N, K;
    if (!(cin >> M >> N >> K)) return 0;
    vector<vector<int>> a(M, vector<int>(N));
    for (int i = 0; i < M; ++i) {
        for (int j = 0; j < N; ++j) cin >> a[i][j];
    }

    vector<array<int, 11>> dp(N);
    for (auto &arr : dp) arr.fill(0);

    for (int i = 0; i < M; ++i) {
        for (int j = 0; j < N; ++j) {
            if (a[i][j] == 1) {
                dp[j].fill(0);
                continue;
            }
            int c = (a[i][j] == 2 ? 1 : 0);
            if (i == 0 && j == 0) {
                if (c <= K) dp[0][c] = 1;
                continue;
            }
            array<int, 11> nxt{};
            nxt.fill(0);
            for (int t = c; t <= K; ++t) {
                long long ways = dp[j][t - c];
                if (j > 0) ways += dp[j - 1][t - c];
                nxt[t] = (int)(ways % MOD);
            }
            dp[j] = nxt;
        }
    }

    long long ans = 0;
    for (int t = 0; t <= K; ++t) ans = (ans + dp[N - 1][t]) % MOD;
    cout << ans << '\n';
    return 0;
}
