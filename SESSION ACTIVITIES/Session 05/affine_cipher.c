#include <stdio.h>
#include <string.h>
#include <ctype.h>

int gcd(int a, int b) {
    while (b != 0) {
        int t = b;
        b = a % b;
        a = t;
    }
    return a;
}

int modInverse(int a, int m) {
    a = ((a % m) + m) % m;
    for (int x = 1; x < m; x++) {
        if ((a * x) % m == 1) {
            return x;
        }
    }
    return -1;
}

void affineEncrypt(const char text[], int a, int b, char out[]) {
    int i;
    for (i = 0; text[i] != '\0'; i++) {
        if (isupper((unsigned char)text[i])) {
            int p = text[i] - 'A';
            out[i] = (char)(((a * p + b) % 26) + 'A');
        } else if (islower((unsigned char)text[i])) {
            int p = text[i] - 'a';
            out[i] = (char)(((a * p + b) % 26) + 'a');
        } else {
            out[i] = text[i];
        }
    }
    out[i] = '\0';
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
    char message[256], encrypted[256], decrypted[256];
    int a, b;

    printf("===== Affine Caesar Cipher: C = (a*p + b) mod 26 =====\n");
    printf("a. Limitations on b: None (any integer; taken mod 26 -> 0..25).\n");
    printf("b. Disallowed values of a (gcd(a, 26) != 1):\n   ");
    for (int i = 0; i < 26; i++) {
        if (gcd(i, 26) != 1) printf("%d ", i);
    }
    printf("\n\n");

    printf("Enter plaintext message: ");
    if (fgets(message, sizeof(message), stdin) == NULL) return 1;
    message[strcspn(message, "\r\n")] = '\0';

    printf("Enter key a (must be coprime with 26): ");
    if (scanf("%d", &a) != 1 || gcd(((a % 26) + 26) % 26, 26) != 1) {
        printf("Invalid key a! gcd(a, 26) must be 1 for a one-to-one mapping.\n");
        return 1;
    }

    printf("Enter key b (0 - 25): ");
    if (scanf("%d", &b) != 1) return 1;
    b = ((b % 26) + 26) % 26;

    int aInv = modInverse(a, 26);
    affineEncrypt(message, a, b, encrypted);
    affineDecrypt(encrypted, aInv, b, decrypted);

    printf("\nModular Inverse a^-1 mod 26: %d\n", aInv);
    printf("Encrypted Text (Ciphertext): %s\n", encrypted);
    printf("Decrypted Text (Plaintext) : %s\n", decrypted);
    return 0;
}
