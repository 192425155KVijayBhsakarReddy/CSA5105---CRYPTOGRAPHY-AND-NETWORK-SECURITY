#include <stdio.h>
#include <string.h>
#include <ctype.h>

int modInverse(int a, int m) {
    a = ((a % m) + m) % m;
    for (int x = 1; x < m; x++) {
        if ((a * x) % m == 1) {
            return x;
        }
    }
    return -1;
}

void affineDecrypt(const char text[], int aInv, int b, char out[]) {
    int i;
    for (i = 0; text[i] != '\0'; i++) {
        if (isupper((unsigned char)text[i])) {
            int c = text[i] - 'A';
            out[i] = (char)(((aInv * (c - b + 26)) % 26) + 'A');
        } else if (islower((unsigned char)text[i])) {
            int c = text[i] - 'a';
            out[i] = (char)(((aInv * (c - b + 26)) % 26) + 'a');
        } else {
            out[i] = text[i];
        }
    }
    out[i] = '\0';
}

int main(void) {
    /*
     * Frequency analysis assumptions for English:
     *   Most frequent letter       : 'E' (4)  -> ciphertext 'B' (1)
     *   Second most frequent letter: 'T' (19) -> ciphertext 'U' (20)
     *
     * System of congruences (mod 26):
     *   4a + b  ≡ 1  (mod 26)
     *   19a + b ≡ 20 (mod 26)
     * Subtract:
     *   15a ≡ 19 (mod 26)
     */
    int p1 = 'E' - 'A', c1 = 'B' - 'A';
    int p2 = 'T' - 'A', c2 = 'U' - 'A';

    int diffP = ((p2 - p1) % 26 + 26) % 26; /* 15 */
    int diffC = ((c2 - c1) % 26 + 26) % 26; /* 19 */

    int diffPInv = modInverse(diffP, 26);   /* 7  */
    int a = (diffPInv * diffC) % 26;        /* 3  */
    int b = ((c1 - a * p1) % 26 + 26) % 26; /* 15 */
    int aInv = modInverse(a, 26);           /* 9  */

    printf("===== Breaking the Affine Cipher =====\n");
    printf("Mapping: E(4) -> B(1), T(19) -> U(20)\n");
    printf("Solving: %da ≡ %d (mod 26)\n", diffP, diffC);
    printf("Recovered Key: a = %d, b = %d (a^-1 = %d mod 26)\n", a, b, aInv);
    printf("Encryption: C = (%dp + %d) mod 26\n", a, b);
    printf("Decryption: p = %d(C - %d) mod 26\n\n", aInv, b);

    char cipher[256], plain[256];
    printf("Enter ciphertext to decrypt: ");
    if (fgets(cipher, sizeof(cipher), stdin) == NULL) return 1;
    cipher[strcspn(cipher, "\r\n")] = '\0';

    affineDecrypt(cipher, aInv, b, plain);
    printf("\nDecrypted Plaintext: %s\n", plain);
    return 0;
}
