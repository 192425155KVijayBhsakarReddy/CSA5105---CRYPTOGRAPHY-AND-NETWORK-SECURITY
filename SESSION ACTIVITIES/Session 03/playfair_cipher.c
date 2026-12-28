#include <stdio.h>
#include <string.h>
#include <ctype.h>

char matrix[5][5];

void buildMatrix(const char key[]) {
    int used[26] = {0};
    used['J' - 'A'] = 1; /* Merge J into I */
    int r = 0, c = 0;

    for (int i = 0; key[i] != '\0'; i++) {
        if (!isalpha((unsigned char)key[i])) continue;
        char ch = (char)toupper((unsigned char)key[i]);
        if (ch == 'J') ch = 'I';
        if (!used[ch - 'A']) {
            used[ch - 'A'] = 1;
            matrix[r][c++] = ch;
            if (c == 5) { c = 0; r++; }
        }
    }
    for (char ch = 'A'; ch <= 'Z'; ch++) {
        if (!used[ch - 'A']) {
            matrix[r][c++] = ch;
            if (c == 5) { c = 0; r++; }
        }
    }
}

void printMatrix(void) {
    printf("\nPlayfair 5x5 Key Matrix:\n");
    for (int r = 0; r < 5; r++) {
        for (int c = 0; c < 5; c++) {
            printf(" %c ", matrix[r][c]);
        }
        printf("\n");
    }
}

void findPos(char ch, int *row, int *col) {
    if (ch == 'J') ch = 'I';
    for (int r = 0; r < 5; r++) {
        for (int c = 0; c < 5; c++) {
            if (matrix[r][c] == ch) {
                *row = r;
                *col = c;
                return;
            }
        }
    }
}

void preparePlaintext(const char input[], char out[]) {
    char clean[256];
    int len = 0;
    for (int i = 0; input[i] != '\0'; i++) {
        if (isalpha((unsigned char)input[i])) {
            char ch = (char)toupper((unsigned char)input[i]);
            if (ch == 'J') ch = 'I';
            clean[len++] = ch;
        }
    }
    clean[len] = '\0';

    int p = 0;
    for (int i = 0; i < len; ) {
        char a = clean[i];
        char b = (i + 1 < len) ? clean[i + 1] : 'X';
        if (a == b) {
            out[p++] = a;
            out[p++] = 'X';
            i += 1;
        } else {
            out[p++] = a;
            out[p++] = b;
            i += 2;
        }
    }
    out[p] = '\0';
}

void playfairProcess(const char in[], char out[], int dir) {
    int n = (int)strlen(in);
    for (int i = 0; i < n; i += 2) {
        int r1, c1, r2, c2;
        findPos(in[i], &r1, &c1);
        findPos(in[i + 1], &r2, &c2);

        if (r1 == r2) {
            out[i]     = matrix[r1][(c1 + dir + 5) % 5];
            out[i + 1] = matrix[r2][(c2 + dir + 5) % 5];
        } else if (c1 == c2) {
            out[i]     = matrix[(r1 + dir + 5) % 5][c1];
            out[i + 1] = matrix[(r2 + dir + 5) % 5][c2];
        } else {
            out[i]     = matrix[r1][c2];
            out[i + 1] = matrix[r2][c1];
        }
    }
    out[n] = '\0';
}

int main(void) {
    char key[128], message[256];
    char prepared[256], encrypted[256], decrypted[256];

    printf("===== Playfair Cipher Program =====\n");
    printf("Enter keyword: ");
    if (fgets(key, sizeof(key), stdin) == NULL) return 1;
    key[strcspn(key, "\r\n")] = '\0';

    printf("Enter plaintext message: ");
    if (fgets(message, sizeof(message), stdin) == NULL) return 1;
    message[strcspn(message, "\r\n")] = '\0';

    buildMatrix(key);
    printMatrix();

    preparePlaintext(message, prepared);
    playfairProcess(prepared, encrypted, +1);
    playfairProcess(encrypted, decrypted, -1);

    printf("\nPrepared Digraphs : %s\n", prepared);
    printf("Encrypted Text    : %s\n", encrypted);
    printf("Decrypted Text    : %s\n", decrypted);
    return 0;
}
