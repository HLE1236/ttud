#include <bits/stdc++.h>
using namespace std;

struct Node {
    int nxt[2];
    bool is_word;
    Node() {
        nxt[0] = nxt[1] = -1;
        is_word = false;
    }
};

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int n;
    if (!(cin >> n)) return 0;

    vector<string> grid(n, string(n, '0'));
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            char ch;
            cin >> ch;
            grid[i][j] = ch;
        }
    }

    int m;
    cin >> m;
    vector<Node> trie;
    trie.reserve(min(m * 50 + 5, 5000005));
    trie.emplace_back();

    for (int i = 0; i < m; i++) {
        string w;
        cin >> w;
        int cur = 0;
        for (char ch : w) {
            int b = ch - '0';
            if (trie[cur].nxt[b] == -1) {
                trie[cur].nxt[b] = (int)trie.size();
                trie.emplace_back();
            }
            cur = trie[cur].nxt[b];
        }
        trie[cur].is_word = true;
    }

    long long ans = 0;
    for (int i = 0; i < n; i++) {
        for (int j = 0; j < n; j++) {
            int cur = 0;
            int lim = min(n, j + 50);
            for (int k = j; k < lim; k++) {
                int b = grid[i][k] - '0';
                if (trie[cur].nxt[b] == -1) break;
                cur = trie[cur].nxt[b];
                if (trie[cur].is_word) ans++;
            }
        }
    }

    cout << ans << "\n";
    return 0;
}
