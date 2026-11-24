#include <bits/stdc++.h>
using namespace std;

struct FenwickMax {
    int n;
    vector<int> tree;
    FenwickMax(int n) : n(n), tree(n + 1, 0) {}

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

    vector<long long> a(n);
    vector<long long> vals;
    vals.reserve(n);

    for (int i = 0; i < n; i++) {
        cin >> a[i];
        if (a[i] != 0) {
            vals.push_back(llabs(a[i]));
        }
    }

    if (vals.empty()) {
        cout << 0 << "\n";
        return 0;
    }

    sort(vals.begin(), vals.end());
    vals.erase(unique(vals.begin(), vals.end()), vals.end());

    int m = (int)vals.size();
    FenwickMax bit_pos(m), bit_neg(m);
    int ans = 0;

    for (int i = 0; i < n; i++) {
        if (a[i] == 0) continue;
        long long ab = llabs(a[i]);
        int id = (int)(lower_bound(vals.begin(), vals.end(), ab) - vals.begin()) + 1;
        if (a[i] > 0) {
            int cur = bit_neg.query(id - 1) + 1;
            bit_pos.update(id, cur);
            ans = max(ans, cur);
        } else {
            int cur = bit_pos.query(id - 1) + 1;
            bit_neg.update(id, cur);
            ans = max(ans, cur);
        }
    }

    cout << ans << "\n";
    return 0;
}
