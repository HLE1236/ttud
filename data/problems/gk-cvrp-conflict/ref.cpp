#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, K, Q;
    if (!(cin >> n >> K >> Q)) return 0;

    vector<int> d(n);
    for (int i = 0; i < n; i++) cin >> d[i];

    vector<vector<int>> c(n + 1, vector<int>(n + 1));
    for (int i = 0; i <= n; i++) {
        for (int j = 0; j <= n; j++) {
            cin >> c[i][j];
        }
    }

    int M;
    cin >> M;
    vector<int> conflict_mask(n, 0);
    for (int i = 0; i < M; i++) {
        int u, v;
        cin >> u >> v;
        --u; --v;
        conflict_mask[u] |= (1 << v);
        conflict_mask[v] |= (1 << u);
    }

    const int INF = 1e9;
    int FULL = (1 << n) - 1;

    vector<vector<int>> hk(1 << n, vector<int>(n, INF));
    for (int i = 0; i < n; i++) {
        hk[1 << i][i] = c[0][i + 1];
    }
    for (int mask = 1; mask <= FULL; mask++) {
        for (int last = 0; last < n; last++) {
            if (!(mask & (1 << last)) || hk[mask][last] >= INF) continue;
            int rem = FULL ^ mask;
            while (rem) {
                int nxt = __builtin_ctz(rem);
                rem &= rem - 1;
                int nmask = mask | (1 << nxt);
                hk[nmask][nxt] = min(hk[nmask][nxt], hk[mask][last] + c[last + 1][nxt + 1]);
            }
        }
    }

    vector<int> tour_cost(1 << n, INF);
    for (int mask = 1; mask <= FULL; mask++) {
        int load = 0;
        bool ok = true;
        for (int i = 0; i < n; i++) {
            if (mask & (1 << i)) {
                load += d[i];
                if (mask & conflict_mask[i]) {
                    ok = false;
                    break;
                }
            }
        }
        if (!ok || load > Q) continue;
        int best = INF;
        for (int last = 0; last < n; last++) {
            if (mask & (1 << last)) {
                best = min(best, hk[mask][last] + c[last + 1][0]);
            }
        }
        tour_cost[mask] = best;
    }

    vector<int> dp(1 << n, INF);
    dp[0] = 0;
    for (int k = 0; k < K; k++) {
        vector<int> ndp = dp;
        for (int mask = 1; mask <= FULL; mask++) {
            for (int sub = mask; sub > 0; sub = (sub - 1) & mask) {
                if (tour_cost[sub] < INF && dp[mask ^ sub] < INF) {
                    ndp[mask] = min(ndp[mask], dp[mask ^ sub] + tour_cost[sub]);
                }
            }
        }
        dp.swap(ndp);
    }

    cout << (dp[FULL] >= INF ? -1 : dp[FULL]) << "\n";
    return 0;
}
