#include <bits/stdc++.h>
using namespace std;

const int MAXS = 120000;
int ways[MAXS];
int x[7];
bool used[10];

void Try(int idx) {
    if (idx == 7) {
        int bkit = 1000 * x[0] + 100 * x[1] + 10 * x[2] + x[3];
        int husti = 10000 * x[4] + 1000 * x[5] + 100 * x[6] + 10 * x[3] + x[2];
        ways[bkit + husti]++;
        return;
    }
    for (int d = 0; d <= 9; ++d) {
        if (used[d]) continue;
        if ((idx == 0 || idx == 4) && d == 0) continue;
        used[d] = true;
        x[idx] = d;
        Try(idx + 1);
        used[d] = false;
    }
}

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    Try(0);
    int Q;
    if (!(cin >> Q)) return 0;
    while (Q--) {
        long long N;
        cin >> N;
        cout << (N >= 0 && N < MAXS ? ways[N] : 0) << '\n';
    }
    return 0;
}
