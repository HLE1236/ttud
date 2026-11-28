#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    int prev;
    cin >> prev;
    int cur = 1, best = 0;
    for (int i = 1; i < n; ++i) {
        int x;
        cin >> x;
        if ((x ^ prev) & 1) {
            ++cur;
            if (cur > best) best = cur;
        } else {
            cur = 1;
        }
        prev = x;
    }
    cout << best << '\n';
    return 0;
}
