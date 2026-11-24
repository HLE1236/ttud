#include <bits/stdc++.h>
using namespace std;

int m, n, E;
int a[20][20];
int min_rem[20][20];
string path;
vector<pair<int, string>> ans;

void dfs(int r, int c, int cur_sum) {
    if (r == m - 1 && c == n - 1) {
        ans.emplace_back(cur_sum, path);
        return;
    }
    if (r + 1 < m && cur_sum + min_rem[r + 1][c] <= E) {
        path.push_back('D');
        dfs(r + 1, c, cur_sum + a[r + 1][c]);
        path.pop_back();
    }
    if (c + 1 < n && cur_sum + min_rem[r][c + 1] <= E) {
        path.push_back('R');
        dfs(r, c + 1, cur_sum + a[r][c + 1]);
        path.pop_back();
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> m >> n >> E)) return 0;
    for (int i = 0; i < m; i++) {
        for (int j = 0; j < n; j++) {
            cin >> a[i][j];
        }
    }

    const int INF = 1e9;
    for (int i = m - 1; i >= 0; i--) {
        for (int j = n - 1; j >= 0; j--) {
            if (i == m - 1 && j == n - 1) {
                min_rem[i][j] = a[i][j];
            } else {
                int best = INF;
                if (i + 1 < m) best = min(best, min_rem[i + 1][j]);
                if (j + 1 < n) best = min(best, min_rem[i][j + 1]);
                min_rem[i][j] = a[i][j] + best;
            }
        }
    }

    if (min_rem[0][0] <= E) {
        dfs(0, 0, a[0][0]);
    }

    cout << ans.size() << "\n";
    for (const auto& p : ans) {
        cout << p.first << " " << p.second << "\n";
    }
    return 0;
}
