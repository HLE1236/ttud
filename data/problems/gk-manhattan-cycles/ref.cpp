#include <bits/stdc++.h>
using namespace std;

int n;
long long L, ans = 0;
int x[15], y[15];
bool vis[15];

inline int dist(int i, int j) {
    return abs(x[i] - x[j]) + abs(y[i] - y[j]);
}

void Try(int step, int prev, long long cur_dist) {
    if (cur_dist > L) return;
    if (step == n) {
        if (cur_dist + dist(prev, 0) <= L) ans++;
        return;
    }
    for (int v = 1; v < n; v++) {
        if (!vis[v]) {
            vis[v] = true;
            Try(step + 1, v, cur_dist + dist(prev, v));
            vis[v] = false;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> n)) return 0;
    for (int i = 0; i < n; i++) cin >> x[i] >> y[i];
    cin >> L;

    vis[0] = true;
    Try(1, 0, 0);
    cout << ans << "\n";
    return 0;
}
