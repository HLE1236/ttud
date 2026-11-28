#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int M, N;
    if (!(cin >> M >> N)) return 0;
    vector<vector<long long>> a(M, vector<long long>(N));
    for (int i = 0; i < M; ++i) {
        for (int j = 0; j < N; ++j) cin >> a[i][j];
    }

    vector<long long> dp(M), ndp(M);
    for (int i = 0; i < M; ++i) dp[i] = a[i][0];

    for (int j = 1; j < N; ++j) {
        for (int i = 0; i < M; ++i) {
            int up = (i == 0 ? M - 1 : i - 1);
            int dn = (i + 1 == M ? 0 : i + 1);
            ndp[i] = max({dp[up], dp[i], dp[dn]}) + a[i][j];
        }
        dp.swap(ndp);
    }

    cout << *max_element(dp.begin(), dp.end()) << '\n';
    return 0;
}
