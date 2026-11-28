#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    long long T;
    if (!(cin >> n >> T)) return 0;

    int total = 0, cur_run = 0, max_run = 0;
    for (int i = 0; i < n; ++i) {
        long long x;
        cin >> x;
        if (x > T) {
            ++total;
            ++cur_run;
            if (cur_run > max_run) max_run = cur_run;
        } else {
            cur_run = 0;
        }
    }

    cout << total << ' ' << max_run << '\n';
    return 0;
}
