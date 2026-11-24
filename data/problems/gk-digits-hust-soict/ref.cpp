#include <bits/stdc++.h>
using namespace std;

const int MAX_SUM = 110000;
int cnt[MAX_SUM + 5];
bool used[10];
int d[7]; // 0:H, 1:U, 2:S, 3:T, 4:O, 5:I, 6:C

void backtrack(int idx) {
    if (idx == 7) {
        int hust = d[0] * 1000 + d[1] * 100 + d[2] * 10 + d[3];
        int soict = d[2] * 10000 + d[4] * 1000 + d[5] * 100 + d[6] * 10 + d[3];
        cnt[hust + soict]++;
        return;
    }
    int start = (idx == 0 || idx == 2) ? 1 : 0; // H != 0, S != 0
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

    backtrack(0);

    int T;
    if (!(cin >> T)) return 0;
    while (T--) {
        long long n;
        cin >> n;
        if (n < 0 || n > MAX_SUM) {
            cout << 0 << "\n";
        } else {
            cout << cnt[n] << "\n";
        }
    }
    return 0;
}
