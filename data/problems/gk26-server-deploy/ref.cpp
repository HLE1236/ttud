#include <bits/stdc++.h>
using namespace std;

int N, M, K;
int c_ord[20], conf[20];
int load_s[10], mask_s[10];
int best_ans = INT_MAX, lb = 0;

void Try(int idx, int cur_max) {
    if (best_ans == lb) return;
    if (idx == N) {
        if (cur_max < best_ans) best_ans = cur_max;
        return;
    }
    int w = c_ord[idx];
    int cm = conf[idx];
    for (int j = 0; j < M; ++j) {
        if (mask_s[j] & cm) continue;
        int nl = load_s[j] + w;
        if (nl >= best_ans) continue;
        bool was_empty = (load_s[j] == 0);
        load_s[j] = nl;
        mask_s[j] |= (1 << idx);
        Try(idx + 1, max(cur_max, nl));
        load_s[j] -= w;
        mask_s[j] ^= (1 << idx);
        if (was_empty) break;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> N >> M >> K)) return 0;
    vector<int> c(N);
    int total = 0, mx = 0;
    for (int i = 0; i < N; ++i) {
        cin >> c[i];
        total += c[i];
        mx = max(mx, c[i]);
    }
    lb = max(mx, (total + M - 1) / M);

    vector<vector<int>> adj(N);
    for (int i = 0; i < K; ++i) {
        int u, v;
        cin >> u >> v;
        --u; --v;
        adj[u].push_back(v);
        adj[v].push_back(u);
    }

    vector<int> ord(N);
    iota(ord.begin(), ord.end(), 0);
    sort(ord.begin(), ord.end(), [&](int a, int b) {
        if (c[a] != c[b]) return c[a] > c[b];
        return adj[a].size() > adj[b].size();
    });
    vector<int> pos(N);
    for (int i = 0; i < N; ++i) {
        pos[ord[i]] = i;
        c_ord[i] = c[ord[i]];
    }
    for (int u = 0; u < N; ++u) {
        for (int v : adj[u]) conf[pos[u]] |= (1 << pos[v]);
    }

    Try(0, 0);
    cout << (best_ans == INT_MAX ? -1 : best_ans) << '\n';
    return 0;
}
