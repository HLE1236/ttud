#include <bits/stdc++.h>
using namespace std;

int N;
long long L, d[15][15], ans_cnt = 0;
bool vis[15];

void Try(int step, int u, long long cur) {
    if (step == N) {
        if (cur + d[u][0] <= L) ++ans_cnt;
        return;
    }
    for (int v = 1; v < N; ++v) {
        if (vis[v]) continue;
        long long nxt = cur + d[u][v];
        if (nxt + d[v][0] > L) continue;
        vis[v] = true;
        Try(step + 1, v, nxt);
        vis[v] = false;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> N >> L)) return 0;
    vector<long long> x(N), y(N);
    for (int i = 0; i < N; ++i) cin >> x[i] >> y[i];
    for (int i = 0; i < N; ++i) {
        for (int j = 0; j < N; ++j) {
            d[i][j] = llabs(x[i] - x[j]) + llabs(y[i] - y[j]);
        }
    }
    vis[0] = true;
    Try(1, 0, 0);
    cout << ans_cnt << '\n';
    return 0;
}
