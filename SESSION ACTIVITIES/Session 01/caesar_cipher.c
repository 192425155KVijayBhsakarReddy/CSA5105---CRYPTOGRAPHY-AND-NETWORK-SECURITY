#include <stdio.h>
#include <string.h>
#include <ctype.h>

void caesarEncrypt(char text[], int k) {
    for (int i = 0; text[i] != '\0'; i++) {
        if (isupper((unsigned char)text[i])) {
            text[i] = (char)(((text[i] - 'A' + k) % 26) + 'A');
        } else if (islower((unsigned char)text[i])) {
            text[i] = (char)(((text[i] - 'a' + k) % 26) + 'a');
        }
    }
}

void caesarDecrypt(char text[], int k) {
    for (int i = 0; text[i] != '\0'; i++) {
        if (isupper((unsigned char)text[i])) {
            text[i] = (char)(((text[i] - 'A' - k + 26) % 26) + 'A');
        } else if (islower((unsigned char)text[i])) {
            text[i] = (char)(((text[i] - 'a' - k + 26) % 26) + 'a');
        }
    }
}

int main(void) {
    char message[256];
    char buffer[256];
    int k;

    printf("===== Caesar Cipher Program =====\n");
    printf("Enter the plaintext message: ");
    if (fgets(message, sizeof(message), stdin) == NULL) {
        printf("Error reading input.\n");
        return 1;
    }

    /* Remove trailing newline if present */
    size_t len = strlen(message);
    if (len > 0 && message[len - 1] == '\n') {
        message[len - 1] = '\0';
    }

    printf("Enter shift value k (1 - 25): ");
    if (scanf("%d", &k) != 1 || k < 1 || k > 25) {
        printf("Invalid key! Please enter an integer between 1 and 25.\n");
        return 1;
    }

    strcpy(buffer, message);

    caesarEncrypt(buffer, k);
    printf("\nEncrypted Text (Ciphertext): %s\n", buffer);

    caesarDecrypt(buffer, k);
    printf("Decrypted Text (Plaintext) : %s\n", buffer);

    return 0;
}
