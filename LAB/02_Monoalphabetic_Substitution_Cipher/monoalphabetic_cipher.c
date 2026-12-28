#include <stdio.h>
#include <string.h>
#include <ctype.h>

int isValidKey(const char key[]) {
    if (strlen(key) != 26) {
        return 0;
    }
    int seen[26] = {0};
    for (int i = 0; i < 26; i++) {
        if (!isalpha((unsigned char)key[i])) {
            return 0;
        }
        int idx = toupper((unsigned char)key[i]) - 'A';
        if (seen[idx]) {
            return 0;
        }
        seen[idx] = 1;
    }
    return 1;
}

void monoEncrypt(const char text[], const char key[], char out[]) {
    int i;
    for (i = 0; text[i] != '\0'; i++) {
        if (isupper((unsigned char)text[i])) {
            out[i] = (char)toupper((unsigned char)key[text[i] - 'A']);
        } else if (islower((unsigned char)text[i])) {
            out[i] = (char)tolower((unsigned char)key[text[i] - 'a']);
        } else {
            out[i] = text[i];
        }
    }
    out[i] = '\0';
}

void monoDecrypt(const char text[], const char key[], char out[]) {
    char inv[26];
    for (int i = 0; i < 26; i++) {
        int idx = toupper((unsigned char)key[i]) - 'A';
        inv[idx] = (char)('A' + i);
    }

    int i;
    for (i = 0; text[i] != '\0'; i++) {
        if (isupper((unsigned char)text[i])) {
            out[i] = inv[text[i] - 'A'];
        } else if (islower((unsigned char)text[i])) {
            out[i] = (char)tolower((unsigned char)inv[text[i] - 'a']);
        } else {
            out[i] = text[i];
        }
    }
    out[i] = '\0';
}

int main(void) {
    char key[64];
    char message[256], encrypted[256], decrypted[256];

    printf("===== Monoalphabetic Substitution Cipher =====\n");
    printf("Enter 26-letter substitution key: ");
    if (fgets(key, sizeof(key), stdin) == NULL) return 1;
    key[strcspn(key, "\r\n")] = '\0';

    if (!isValidKey(key)) {
        printf("Invalid key! Must contain all 26 unique letters A-Z.\n");
        return 1;
    }

    printf("Enter plaintext message: ");
    if (fgets(message, sizeof(message), stdin) == NULL) return 1;
    message[strcspn(message, "\r\n")] = '\0';

    monoEncrypt(message, key, encrypted);
    monoDecrypt(encrypted, key, decrypted);

    printf("\nEncrypted Text (Ciphertext): %s\n", encrypted);
    printf("Decrypted Text (Plaintext) : %s\n", decrypted);
    return 0;
}
