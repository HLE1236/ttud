#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long D;
    if (!(cin >> n >> D)) return 0;
    long long prev;
    cin >> prev;
    int ans = 1;
    for (int i = 1; i < n; ++i) {
        long long cur;
        cin >> cur;
        if (cur <= prev || cur - prev > D) ++ans;
        prev = cur;
    }
    cout << ans << '\n';
    return 0;
}
