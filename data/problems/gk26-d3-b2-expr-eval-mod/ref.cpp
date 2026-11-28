#include <bits/stdc++.h>
using namespace std;

const long long MOD = 1000000007LL;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];
    vector<int> b(max(0, n - 1));
    for (int i = 0; i < n - 1; ++i) cin >> b[i];

    vector<long long> terms;
    terms.reserve(n);
    terms.push_back(a[0] % MOD);

    for (int i = 1; i < n; ++i) {
        long long x = a[i] % MOD;
        int op = b[i - 1];
        if (op == 2) {
            terms.back() = (terms.back() * x) % MOD;
        } else if (op == 1) {
            terms.push_back(x);
        } else {
            terms.push_back((MOD - x) % MOD);
        }
    }

    long long ans = 0;
    for (long long v : terms) ans = (ans + v) % MOD;
    cout << ans << '\n';
    return 0;
}
