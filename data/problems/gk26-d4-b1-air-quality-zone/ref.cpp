#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long A, B;
    if (!(cin >> n >> A >> B)) return 0;
    int good = 0, danger = 0;
    for (int i = 0; i < n; ++i) {
        long long x;
        cin >> x;
        if (x < A) ++good;
        else if (x > B) ++danger;
    }
    cout << good << ' ' << danger << ' ' << (good + danger) << '\n';
    return 0;
}
