#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long L, H;
    if (!(cin >> n >> L >> H)) return 0;
    vector<long long> pref(n + 1, 0);
    for (int i = 1; i <= n; ++i) {
        long long x;
        cin >> x;
        pref[i] = pref[i - 1] + x;
    }
    int m;
    cin >> m;
    int under = 0, over = 0;
    while (m--) {
        int u, v;
        cin >> u >> v;
        long long s = pref[v] - pref[u - 1];
        if (s < L) ++under;
        else if (s > H) ++over;
    }
    cout << under << ' ' << over << '\n';
    return 0;
}
