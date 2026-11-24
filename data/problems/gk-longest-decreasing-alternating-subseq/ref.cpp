#include <bits/stdc++.h>
using namespace std;

struct BIT {
    int n;
    vector<int> t;
    BIT(int n) : n(n), t(n + 1, 0) {}
    void update(int i, int v) {
        for (; i <= n; i += i & -i) t[i] = max(t[i], v);
    }
    int query(int i) {
        int res = 0;
        for (; i > 0; i -= i & -i) res = max(res, t[i]);
        return res;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        int n;
        cin >> n;
        vector<long long> a(n), vals(n);
        for (int i = 0; i < n; i++) {
            cin >> a[i];
            vals[i] = a[i];
        }
        sort(vals.rbegin(), vals.rend());
        vals.erase(unique(vals.begin(), vals.end()), vals.end());
        int m = (int)vals.size();

        BIT bit[2] = {BIT(m), BIT(m)};
        int ans = 0;
        for (int i = 0; i < n; i++) {
            int id = (int)(lower_bound(vals.begin(), vals.end(), a[i], greater<long long>()) - vals.begin()) + 1;
            int p = (int)(a[i] & 1LL);
            int cur = 1 + bit[1 - p].query(id - 1);
            bit[p].update(id, cur);
            ans = max(ans, cur);
        }
        cout << ans << "\n";
    }
    return 0;
}
