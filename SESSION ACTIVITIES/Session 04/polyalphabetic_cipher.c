#include <stdio.h>
#include <string.h>
#include <ctype.h>

void vigenereProcess(const char text[], const char key[], char out[], int encrypt) {
    int keyLen = (int)strlen(key);
    int j = 0;

    int i;
    for (i = 0; text[i] != '\0'; i++) {
        if (isalpha((unsigned char)text[i])) {
            int shift = toupper((unsigned char)key[j % keyLen]) - 'A';
            if (!encrypt) shift = -shift;

            if (isupper((unsigned char)text[i])) {
                out[i] = (char)(((text[i] - 'A' + shift + 26) % 26) + 'A');
            } else {
                out[i] = (char)(((text[i] - 'a' + shift + 26) % 26) + 'a');
            }
            j++;
        } else {
            out[i] = text[i];
        }
    }
    out[i] = '\0';
}

int main(void) {
    char message[256], key[128], cleanKey[128];
    char encrypted[256], decrypted[256];

    printf("===== Polyalphabetic Substitution Cipher (Vigenere) =====\n");
    printf("Enter plaintext message: ");
    if (fgets(message, sizeof(message), stdin) == NULL) return 1;
    message[strcspn(message, "\r\n")] = '\0';

    printf("Enter alphabetic key: ");
    if (fgets(key, sizeof(key), stdin) == NULL) return 1;
    key[strcspn(key, "\r\n")] = '\0';

    int k = 0;
    for (int i = 0; key[i] != '\0'; i++) {
        if (isalpha((unsigned char)key[i])) {
            cleanKey[k++] = (char)toupper((unsigned char)key[i]);
        }
    }
    cleanKey[k] = '\0';

    if (k == 0) {
        printf("Invalid key! Enter at least one alphabetic character.\n");
        return 1;
    }

    vigenereProcess(message, cleanKey, encrypted, 1);
    vigenereProcess(encrypted, cleanKey, decrypted, 0);

    printf("\nEncrypted Text (Ciphertext): %s\n", encrypted);
    printf("Decrypted Text (Plaintext) : %s\n", decrypted);
    return 0;
}
