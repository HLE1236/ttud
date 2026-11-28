#include <bits/stdc++.h>
using namespace std;

int M, N, E;
int a[15][15], min_rem[15][15];
string path_str;
vector<pair<int, string>> res;

void dfs(int r, int c, int cur) {
    if (r == M - 1 && c == N - 1) {
        res.push_back({cur, path_str});
        return;
    }
    if (r + 1 < M && cur + min_rem[r + 1][c] <= E) {
        path_str.push_back('D');
        dfs(r + 1, c, cur + a[r + 1][c]);
        path_str.pop_back();
    }
    if (c + 1 < N && cur + min_rem[r][c + 1] <= E) {
        path_str.push_back('R');
        dfs(r, c + 1, cur + a[r][c + 1]);
        path_str.pop_back();
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> M >> N >> E)) return 0;
    for (int i = 0; i < M; ++i) {
        for (int j = 0; j < N; ++j) cin >> a[i][j];
    }
    for (int i = M - 1; i >= 0; --i) {
        for (int j = N - 1; j >= 0; --j) {
            int best = INT_MAX;
            if (i == M - 1 && j == N - 1) best = 0;
            if (i + 1 < M) best = min(best, min_rem[i + 1][j]);
            if (j + 1 < N) best = min(best, min_rem[i][j + 1]);
            min_rem[i][j] = a[i][j] + best;
        }
    }
    if (min_rem[0][0] <= E) dfs(0, 0, a[0][0]);
    cout << res.size() << '\n';
    for (auto &p : res) cout << p.first << ' ' << p.second << '\n';
    return 0;
}
