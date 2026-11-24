#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    int prev;
    cin >> prev;

    int cur = 1, ans = 1;
    for (int i = 2; i <= n; i++) {
        int x;
        cin >> x;
        if ((x & 1) != (prev & 1)) {
            cur++;
        } else {
            cur = 1;
        }
        ans = max(ans, cur);
        prev = x;
    }

    cout << (ans >= 2 ? ans : 0) << "\n";
    return 0;
}
