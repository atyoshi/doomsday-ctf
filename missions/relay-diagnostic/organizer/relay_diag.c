/* Harmless relay diagnostic: runtime status only; decode offline. */
#include <stddef.h>
#include <stdio.h>

static const unsigned char encoded_message[] = { 0x1c, 0x17, 0x1d, 0x1a, 0x25, 0x1e, 0x16, 0x52, 0x0c, 0x04, 0x57, 0x17, 0x15, 0x38, 0x29, 0x1a, 0x5f, 0x58, 0x01, 0x0f, 0x02, 0x5c, 0x0d };

/* Retained in the ELF for static analysis; not called at runtime. */
void decode_message(char *message) {
    for (size_t index = 0; index < sizeof(encoded_message); ++index) {
        message[index] = (char)(encoded_message[index] ^ ((0x5A + index) & 0xFF));
    }
    message[sizeof(encoded_message)] = '\0';
}

int main(void) {
    puts("Relay diagnostic ready. Inspect the binary to recover the message.");
    return 0;
}
