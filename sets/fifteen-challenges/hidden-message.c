/* Offline Ghidra exercise. Runtime only prints a status line. */
#include <stdio.h>

void decode_beacon(char *out) {
    static const unsigned char beacon[] = {75, 83, 72, 75, 88, 38, 82, 79, 77, 78, 90};
    for (unsigned i = 0; i < sizeof beacon; ++i)
        out[i] = (char)(beacon[i] - 6);
    out[sizeof beacon] = 0;
}

int main(void) {
    puts("Beacon status: ready for inspection.");
    return 0;
}
