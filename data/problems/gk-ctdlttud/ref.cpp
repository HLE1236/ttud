#include <bits/stdc++.h>
using namespace std;

long long N;
long long ans = 0;
bool used[10];
int d[6]; // 0:C, 1:T, 2:D, 3:L, 4:G, 5:U

void backtrack(int idx) {
    if (idx == 6) {
        long long ctdlgt = d[0] * 100000LL + d[1] * 10000LL + d[2] * 1000LL +
                           d[3] * 100LL + d[4] * 10LL + d[1];
        long long ttud = d[1] * 1000LL + d[1] * 100LL + d[5] * 10LL + d[2];
        if (ctdlgt + ttud == N) {
            ans++;
        }
        return;
    }
    int start = (idx == 0 || idx == 1) ? 1 : 0; // C != 0, T != 0
    for (int val = start; val <= 9; val++) {
        if (!used[val]) {
            used[val] = true;
            d[idx] = val;
            backtrack(idx + 1);
            used[val] = false;
        }
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    if (!(cin >> N)) return 0;
    if (N >= 100000 && N <= 1010000) {
        backtrack(0);
    }
    cout << ans << "\n";
    return 0;
}
