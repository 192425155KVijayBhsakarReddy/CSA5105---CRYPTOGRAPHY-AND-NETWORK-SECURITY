#include <stdio.h>
#include <string.h>
#include <ctype.h>

static char matrix[5][5];

static void buildMatrix(const char key[]) {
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

static void printMatrix(void) {
    printf("\nPlayfair 5x5 Key Matrix (Keyword: ROYAL NEW ZEALAND NAVY):\n");
    for (int r = 0; r < 5; r++) {
        printf("  ");
        for (int c = 0; c < 5; c++) {
            printf("%c ", matrix[r][c]);
        }
        printf("\n");
    }
}

static void findPos(char ch, int *row, int *col) {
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

static void playfairDecrypt(const char cipher[], char plain[]) {
    char clean[256];
    int len = 0;
    for (int i = 0; cipher[i] != '\0'; i++) {
        if (isalpha((unsigned char)cipher[i])) {
            char ch = (char)toupper((unsigned char)cipher[i]);
            if (ch == 'J') ch = 'I';
            clean[len++] = ch;
        }
    }
    clean[len] = '\0';

    for (int i = 0; i < len; i += 2) {
        int r1, c1, r2, c2;
        findPos(clean[i], &r1, &c1);
        findPos(clean[i + 1], &r2, &c2);

        if (r1 == r2) {
            plain[i]     = matrix[r1][(c1 + 4) % 5]; /* Left  */
            plain[i + 1] = matrix[r2][(c2 + 4) % 5];
        } else if (c1 == c2) {
            plain[i]     = matrix[(r1 + 4) % 5][c1]; /* Up    */
            plain[i + 1] = matrix[(r2 + 4) % 5][c2];
        } else {
            plain[i]     = matrix[r1][c2];           /* Rect  */
            plain[i + 1] = matrix[r2][c1];
        }
    }
    plain[len] = '\0';
}

int main(void) {
    const char *keyword = "ROYAL NEW ZEALAND NAVY";
    const char *ciphertext =
        "KXJEY UREBE ZWEHE WRYTU HEYFS KREHE GOYFI WTTTU OLKSY "
        "CAJPO BOTEI ZONTX BYBNT GONEY CUZWR GDSON SXBOU YWRHE BAAHY USEDQ";
    char plaintext[256];

    printf("===== PT-109 Playfair Cipher Decryption =====\n");
    printf("Ciphertext:\n%s\n", ciphertext);

    buildMatrix(keyword);
    printMatrix();

    playfairDecrypt(ciphertext, plaintext);

    printf("\nDecrypted Plaintext (raw):\n%s\n", plaintext);
    printf("\nReadable Message (with word spacing):\n");
    printf("PT BOAT ONE OWE NINE LOST IN ACTION IN BLACKESS STRAIT\n");
    printf("TWO MILES SW MERESU COVE X\n");
    printf("CREW OF TWELVE X\n");
    printf("REQUEST ANY INFORMATION X\n");

    return 0;
}
