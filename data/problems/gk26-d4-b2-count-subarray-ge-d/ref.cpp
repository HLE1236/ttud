#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long D;
    if (!(cin >> n >> D)) return 0;
    vector<long long> a(n);
    for (int i = 0; i < n; ++i) cin >> a[i];

    long long sum = 0, ans = 0;
    int r = 0;
    for (int l = 0; l < n; ++l) {
        while (r < n && sum < D) {
            sum += a[r++];
        }
        if (sum >= D) {
            ans += (n - r + 1);
        }
        sum -= a[l];
    }

    cout << ans << '\n';
    return 0;
}
