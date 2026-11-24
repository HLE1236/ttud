#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int M, N;
    if (!(cin >> M >> N)) return 0;
    vector<vector<int>> a(M, vector<int>(N));
    for (int i = 0; i < M; i++)
        for (int j = 0; j < N; j++)
            cin >> a[i][j];

    vector<int> dp(M), ndp(M);
    for (int i = 0; i < M; i++) dp[i] = a[i][0];

    for (int j = 1; j < N; j++) {
        for (int i = 0; i < M; i++) {
            int up = (i - 1 + M) % M;
            int down = (i + 1) % M;
            ndp[i] = a[i][j] + max({dp[up], dp[i], dp[down]});
        }
        dp.swap(ndp);
    }

    cout << *max_element(dp.begin(), dp.end()) << "\n";
    return 0;
}
