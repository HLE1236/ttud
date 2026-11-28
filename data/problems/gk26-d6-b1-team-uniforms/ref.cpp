#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<int> h(n), g(n), cnt_guest(1000001, 0);
    for (int i = 0; i < n; ++i) {
        cin >> h[i] >> g[i];
        cnt_guest[g[i]]++;
    }
    long long ans = 0;
    for (int i = 0; i < n; ++i) {
        ans += cnt_guest[h[i]];
    }
    cout << ans << '\n';
    return 0;
}
