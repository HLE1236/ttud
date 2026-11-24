#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n, A, B;
    if (!(cin >> n >> A >> B)) return 0;

    int ans = 0;
    for (int i = 0; i < n; i++) {
        int x;
        cin >> x;
        if (x < A || x > B) ans++;
    }

    cout << ans << "\n";
    return 0;
}
