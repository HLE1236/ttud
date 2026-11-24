#include <bits/stdc++.h>
using namespace std;

int n, k;
long long D;
long long c[25][25], min_out[25];
bool vis[25];
long long pickup_dist[15];
int x[25];
int load = 0;
long long f = 0, best = (long long)1e18, rem_lb = 0;

void Try(int step) {
    int prev = x[step - 1];
    if (step == 2 * n) {
        for (int v = n + 1; v <= 2 * n; v++) {
            if (!vis[v]) {
                long long nf = f + c[prev][v];
                if (nf - pickup_dist[v - n] >= D) {
                    best = min(best, nf + c[v][0]);
                }
                return;
            }
        }
        return;
    }
    vector<pair<long long, int>> cands;
    cands.reserve(2 * n);
    for (int v = 1; v <= 2 * n; v++) {
        if (vis[v]) continue;
        if (v <= n && load >= k) continue;
        long long cost = c[prev][v];
        if (v > n) {
            if (!vis[v - n]) continue;
            if (f + cost - pickup_dist[v - n] < D) continue;
        }
        long long nlb = rem_lb - min_out[v];
        if (f + cost + nlb >= best) continue;
        cands.push_back({cost, v});
    }
    sort(cands.begin(), cands.end());
    for (auto [cost, v] : cands) {
        long long nlb = rem_lb - min_out[v];
        if (f + cost + nlb >= best) continue;

        x[step] = v;
        vis[v] = true;
        if (v <= n) {
            load++;
            pickup_dist[v] = f + cost;
        } else {
            load--;
        }
        f += cost;
        rem_lb = nlb;

        Try(step + 1);

        rem_lb += min_out[v];
        f -= cost;
        if (v <= n) load--;
        else load++;
        vis[v] = false;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n >> k >> D)) return 0;
    for (int i = 0; i <= 2 * n; i++) {
        min_out[i] = (long long)1e18;
        for (int j = 0; j <= 2 * n; j++) {
            cin >> c[i][j];
            if (i != j) min_out[i] = min(min_out[i], c[i][j]);
        }
        if (i >= 1) rem_lb += min_out[i];
    }
    x[0] = 0;
    Try(1);
    cout << (best == (long long)1e18 ? -1 : best) << "\n";
    return 0;
}
