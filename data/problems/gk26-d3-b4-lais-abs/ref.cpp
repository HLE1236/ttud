#include <bits/stdc++.h>
using namespace std;

struct MaxBIT {
    int n;
    vector<int> tree;
    MaxBIT(int n) : n(n), tree(n + 1, 0) {}
    void update(int idx, int val) {
        for (; idx <= n; idx += idx & -idx) {
            if (val > tree[idx]) tree[idx] = val;
        }
    }
    int query(int idx) const {
        int res = 0;
        for (; idx > 0; idx -= idx & -idx) {
            if (tree[idx] > res) res = tree[idx];
        }
        return res;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<long long> a(n), vals;
    vals.reserve(n);
    for (int i = 0; i < n; ++i) {
        cin >> a[i];
        if (a[i] != 0) vals.push_back(llabs(a[i]));
    }
    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());

    int m = (int)vals.size();
    MaxBIT bit_pos(m), bit_neg(m);
    int ans = 0;

    for (long long x : a) {
        if (x == 0) continue;
        int r = (int)(lower_bound(vals.begin(), vals.end(), llabs(x)) - vals.begin()) + 1;
        int cur = 0;
        if (x > 0) {
            cur = bit_neg.query(r - 1) + 1;
            bit_pos.update(r, cur);
        } else {
            cur = bit_pos.query(r - 1) + 1;
            bit_neg.update(r, cur);
        }
        if (cur > ans) ans = cur;
    }

    cout << ans << '\n';
    return 0;
}
