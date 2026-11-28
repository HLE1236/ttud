#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    long long L, R;
    if (!(cin >> n >> k >> L >> R)) return 0;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    long long sum = 0;
    for (int i = 0; i < k; ++i) sum += a[i];

    long long ans = 0;
    if (sum >= L && sum <= R && (sum & 1LL) == 0) ++ans;

    for (int i = k; i < n; ++i) {
        sum += a[i] - a[i - k];
        if (sum >= L && sum <= R && (sum & 1LL) == 0) ++ans;
    }

    cout << ans << '\n';
    return 0;
}
