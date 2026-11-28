#include <bits/stdc++.h>
using namespace std;

const long long INF = (1LL << 60);

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int N, K, Q;
    if (!(cin >> N >> K >> Q)) return 0;
    vector<int> d(N);
    for (int i = 0; i < N; ++i) cin >> d[i];
    vector<vector<long long>> c(N + 1, vector<long long>(N + 1));
    for (int i = 0; i <= N; ++i) {
        for (int j = 0; j <= N; ++j) cin >> c[i][j];
    }
    int M;
    cin >> M;
    vector<int> conf(N, 0);
    for (int i = 0; i < M; ++i) {
        int u, v;
        cin >> u >> v;
        --u; --v;
        conf[u] |= (1 << v);
        conf[v] |= (1 << u);
    }

    int FULL = 1 << N;
    // Held-Karp from depot 0: tsp[mask][u] = shortest path 0 -> ... -> (u+1) visiting mask
    vector<vector<long long>> tsp(FULL, vector<long long>(N, INF));
    for (int i = 0; i < N; ++i) tsp[1 << i][i] = c[0][i + 1];
    for (int mask = 1; mask < FULL; ++mask) {
        for (int u = 0; u < N; ++u) {
            if (tsp[mask][u] == INF) continue;
            for (int v = 0; v < N; ++v) {
                if (mask & (1 << v)) continue;
                int nmask = mask | (1 << v);
                tsp[nmask][v] = min(tsp[nmask][v], tsp[mask][u] + c[u + 1][v + 1]);
            }
        }
    }

    vector<long long> route_cost(FULL, INF);
    route_cost[0] = 0;
    for (int mask = 1; mask < FULL; ++mask) {
        int load = 0;
        bool ok = true;
        for (int i = 0; i < N; ++i) {
            if (mask & (1 << i)) {
                load += d[i];
                if (mask & conf[i]) ok = false;
            }
        }
        if (!ok || load > Q) continue;
        long long best = INF;
        for (int u = 0; u < N; ++u) {
            if (tsp[mask][u] < INF) best = min(best, tsp[mask][u] + c[u + 1][0]);
        }
        route_cost[mask] = best;
    }

    vector<long long> dp(FULL, INF);
    dp[0] = 0;
    for (int k = 0; k < K; ++k) {
        vector<long long> ndp = dp;
        for (int mask = 1; mask < FULL; ++mask) {
            for (int sub = mask; sub > 0; sub = (sub - 1) & mask) {
                if (route_cost[sub] < INF && dp[mask ^ sub] < INF) {
                    ndp[mask] = min(ndp[mask], dp[mask ^ sub] + route_cost[sub]);
                }
            }
        }
        dp.swap(ndp);
    }

    cout << (dp[FULL - 1] == INF ? -1 : dp[FULL - 1]) << '\n';
    return 0;
}
