/* Harmless relay diagnostic: stdout only, no arguments required. */
#include <stddef.h>
#include <stdio.h>

static const unsigned char encoded_message[] = { 0x1c, 0x17, 0x1d, 0x1a, 0x25, 0x1e, 0x16, 0x52, 0x0c, 0x04, 0x57, 0x17, 0x15, 0x38, 0x29, 0x1a, 0x5f, 0x58, 0x01, 0x0f, 0x02, 0x5c, 0x0d };

void decode_message(void) {
    char message[sizeof(encoded_message) + 1];
    for (size_t index = 0; index < sizeof(encoded_message); ++index) {
        message[index] = (char)(encoded_message[index] ^ ((0x5A + index) & 0xFF));
    }
    message[sizeof(encoded_message)] = '\0';
    puts(message);
}

int main(void) {
    decode_message();
    return 0;
}
