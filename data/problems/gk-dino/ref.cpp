#include <bits/stdc++.h>
using namespace std;

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;
    vector<int> p(n);
    for (int i = 0; i < n; i++) {
        cin >> p[i];
    }
    string s;
    cin >> s;

    stack<int> cage;
    for (int i = n - 1; i >= 0; i--) {
        cage.push(p[i]);
    }
    queue<int> corridor;

    for (char ch : s) {
        if (ch == 'C') {
            if (!cage.empty()) {
                corridor.push(cage.top());
                cage.pop();
            }
        } else if (ch == 'H') {
            if (!corridor.empty()) {
                cage.push(corridor.front());
                corridor.pop();
            }
        }
    }

    bool first = true;
    while (!cage.empty()) {
        if (!first) cout << ' ';
        cout << cage.top();
        cage.pop();
        first = false;
    }
    cout << "\n";
    return 0;
}
