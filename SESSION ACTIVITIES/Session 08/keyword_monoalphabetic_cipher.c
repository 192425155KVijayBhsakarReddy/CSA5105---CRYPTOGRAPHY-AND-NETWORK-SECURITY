#include <stdio.h>
#include <string.h>
#include <ctype.h>

/* Build 26-letter monoalphabetic cipher sequence from a keyword */
void buildCipherAlphabet(const char keyword[], char cipherAlpha[27]) {
    int used[26] = {0};
    int pos = 0;

    for (int i = 0; keyword[i] != '\0' && pos < 26; i++) {
        if (isalpha((unsigned char)keyword[i])) {
            char ch = (char)toupper((unsigned char)keyword[i]);
            int idx = ch - 'A';
            if (!used[idx]) {
                used[idx] = 1;
                cipherAlpha[pos++] = ch;
            }
        }
    }

    for (int i = 0; i < 26; i++) {
        if (!used[i]) {
            cipherAlpha[pos++] = (char)('A' + i);
        }
    }
    cipherAlpha[26] = '\0';
}

void encryptText(const char plain[], const char cipherAlpha[], char out[]) {
    int i;
    for (i = 0; plain[i] != '\0'; i++) {
        if (isupper((unsigned char)plain[i])) {
            out[i] = cipherAlpha[plain[i] - 'A'];
        } else if (islower((unsigned char)plain[i])) {
            out[i] = (char)tolower((unsigned char)cipherAlpha[plain[i] - 'a']);
        } else {
            out[i] = plain[i];
        }
    }
    out[i] = '\0';
}

void decryptText(const char cipher[], const char cipherAlpha[], char out[]) {
    char inv[26];
    for (int i = 0; i < 26; i++) {
        inv[cipherAlpha[i] - 'A'] = (char)('A' + i);
    }

    int i;
    for (i = 0; cipher[i] != '\0'; i++) {
        if (isupper((unsigned char)cipher[i])) {
            out[i] = inv[cipher[i] - 'A'];
        } else if (islower((unsigned char)cipher[i])) {
            out[i] = (char)tolower((unsigned char)inv[cipher[i] - 'a']);
        } else {
            out[i] = cipher[i];
        }
    }
    out[i] = '\0';
}

int main(void) {
    char keyword[128], cipherAlpha[27];
    char message[256], encrypted[256], decrypted[256];

    printf("===== Keyword Monoalphabetic Substitution Cipher =====\n");
    printf("Enter keyword: ");
    if (fgets(keyword, sizeof(keyword), stdin) == NULL) return 1;
    keyword[strcspn(keyword, "\r\n")] = '\0';

    buildCipherAlphabet(keyword, cipherAlpha);

    printf("\nplain : ");
    for (int i = 0; i < 26; i++) printf("%c ", 'a' + i);
    printf("\ncipher: ");
    for (int i = 0; i < 26; i++) printf("%c ", cipherAlpha[i]);
    printf("\n\n");

    printf("Enter plaintext message: ");
    if (fgets(message, sizeof(message), stdin) == NULL) return 1;
    message[strcspn(message, "\r\n")] = '\0';

    encryptText(message, cipherAlpha, encrypted);
    decryptText(encrypted, cipherAlpha, decrypted);

    printf("\nEncrypted Text (Ciphertext): %s\n", encrypted);
    printf("Decrypted Text (Plaintext) : %s\n", decrypted);

    return 0;
}
