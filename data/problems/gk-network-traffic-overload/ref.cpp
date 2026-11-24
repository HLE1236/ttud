#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long L, H;
    if (!(cin >> n >> L >> H)) return 0;

    vector<long long> pref(n + 1, 0);
    for (int i = 1; i <= n; i++) {
        long long x;
        cin >> x;
        pref[i] = pref[i - 1] + x;
    }

    int m;
    cin >> m;
    int overload_cnt = 0;
    for (int i = 0; i < m; i++) {
        int u, v;
        cin >> u >> v;
        if (pref[v] - pref[u - 1] > H) {
            overload_cnt++;
        }
    }

    cout << overload_cnt << "\n";
    return 0;
}
