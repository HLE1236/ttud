#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, k;
    if (!(cin >> n >> k)) return 0;
    vector<long long> a(n);
    long long mn = 1e9, mx = -1e9;
    for (int i = 0; i < n; i++) {
        cin >> a[i];
        mn = min(mn, a[i]);
        mx = max(mx, a[i]);
    }

    vector<double> pref(n + 1, 0.0);
    auto ok = [&](double mid) -> bool {
        for (int i = 1; i <= n; i++) {
            pref[i] = pref[i - 1] + (a[i - 1] - mid);
        }
        double min_pref = 0.0;
        for (int i = k; i <= n; i++) {
            if (pref[i] - min_pref >= 0.0) return true;
            min_pref = min(min_pref, pref[i - k + 1]);
        }
        return false;
    };

    double lo = (double)mn, hi = (double)mx;
    for (int iter = 0; iter < 65; iter++) {
        double mid = (lo + hi) * 0.5;
        if (ok(mid)) lo = mid;
        else hi = mid;
    }

    cout << fixed << setprecision(5) << lo << "\n";
    return 0;
}
