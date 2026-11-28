#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, K;
    if (!(cin >> n >> K)) return 0;
    vector<double> a(n + 1);
    for (int i = 1; i <= n; ++i) cin >> a[i];

    vector<double> pref(n + 1, 0.0);
    auto check = [&](double mid) -> bool {
        pref[0] = 0.0;
        for (int i = 1; i <= n; ++i) pref[i] = pref[i - 1] + (a[i] - mid);
        double min_pref = 0.0;
        for (int r = K; r <= n; ++r) {
            if (pref[r - K] < min_pref) min_pref = pref[r - K];
            if (pref[r] >= min_pref) return true;
        }
        return false;
    };

    double lo = -1e5, hi = 1e5;
    for (int it = 0; it < 70; ++it) {
        double mid = 0.5 * (lo + hi);
        if (check(mid)) lo = mid;
        else hi = mid;
    }
    cout << fixed << setprecision(5) << lo << '\n';
    return 0;
}
