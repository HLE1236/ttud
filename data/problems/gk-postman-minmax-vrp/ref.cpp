#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, K;
    if (!(cin >> N >> K)) return 0;
    vector<vector<long long>> d(N + 1, vector<long long>(N + 1));
    for (int i = 0; i <= N; i++)
        for (int j = 0; j <= N; j++)
            cin >> d[i][j];

    int M = 1 << N;
    const long long INF = (long long)1e18;
    vector<vector<long long>> tsp(M, vector<long long>(N, INF));
    for (int i = 0; i < N; i++) {
        tsp[1 << i][i] = d[0][i + 1];
    }
    for (int mask = 1; mask < M; mask++) {
        for (int u = 0; u < N; u++) {
            if (tsp[mask][u] >= INF) continue;
            for (int v = 0; v < N; v++) {
                if (!(mask & (1 << v))) {
                    int nmask = mask | (1 << v);
                    tsp[nmask][v] = min(tsp[nmask][v], tsp[mask][u] + d[u + 1][v + 1]);
                }
            }
        }
    }

    vector<long long> best_route(M, INF);
    best_route[0] = 0;
    for (int mask = 1; mask < M; mask++) {
        for (int u = 0; u < N; u++) {
            best_route[mask] = min(best_route[mask], tsp[mask][u]);
        }
    }

    int useK = min(K, N);
    vector<long long> dp = best_route;
    for (int k = 2; k <= useK; k++) {
        vector<long long> ndp(M, INF);
        for (int mask = 0; mask < M; mask++) {
            ndp[mask] = dp[mask];
            for (int sub = mask; sub > 0; sub = (sub - 1) & mask) {
                ndp[mask] = min(ndp[mask], max(dp[mask ^ sub], best_route[sub]));
            }
        }
        dp.swap(ndp);
    }

    cout << dp[M - 1] << "\n";
    return 0;
}
