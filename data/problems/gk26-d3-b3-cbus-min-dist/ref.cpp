#include <bits/stdc++.h>
using namespace std;

int n, k_cap;
long long D;
long long c[25][25], cmin = LLONG_MAX;
long long pick_dist[15], best_ans = LLONG_MAX;
bool vis[25];

void Try(int step, int u, int load, long long f) {
    if (step == 2 * n + 1) {
        best_ans = min(best_ans, f + c[u][0]);
        return;
    }
    int rem = 2 * n + 1 - step;
    for (int v = 1; v <= 2 * n; ++v) {
        if (vis[v]) continue;
        long long nf = f + c[u][v];
        if (nf + rem * cmin >= best_ans) continue;
        if (v <= n) {
            if (load >= k_cap) continue;
            vis[v] = true;
            pick_dist[v] = nf;
            Try(step + 1, v, load + 1, nf);
            vis[v] = false;
        } else {
            int p = v - n;
            if (!vis[p]) continue;
            if (nf - pick_dist[p] < D) continue;
            vis[v] = true;
            Try(step + 1, v, load - 1, nf);
            vis[v] = false;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n >> k_cap >> D)) return 0;
    for (int i = 0; i <= 2 * n; ++i) {
        for (int j = 0; j <= 2 * n; ++j) {
            cin >> c[i][j];
            if (i != j && c[i][j] < cmin) cmin = c[i][j];
        }
    }
    Try(1, 0, 0, 0);
    cout << (best_ans == LLONG_MAX ? -1 : best_ans) << '\n';
    return 0;
}
