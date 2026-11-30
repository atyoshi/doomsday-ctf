#!/usr/bin/env python3
"""PRIVATE organizer generator; never distribute this source to players."""
import argparse
from pathlib import Path

FLAG = b'FLAG{Av3ng3rs_As53mbl3}'


def transform(data):
    return bytes(value ^ ((0x5A + index) & 0xFF) for index, value in enumerate(data))


def generate(path):
    values = ', '.join('0x%02x' % value for value in transform(FLAG))
    content = '''/* Harmless relay diagnostic: runtime status only; decode offline. */
#include <stddef.h>
#include <stdio.h>

static const unsigned char encoded_message[] = { ENCODED };

/* Retained in the ELF for static analysis; not called at runtime. */
void decode_message(char *message) {
    for (size_t index = 0; index < sizeof(encoded_message); ++index) {
        message[index] = (char)(encoded_message[index] ^ ((0x5A + index) & 0xFF));
    }
    message[sizeof(encoded_message)] = '\\0';
}

int main(void) {
    puts("Relay diagnostic ready. Inspect the binary to recover the message.");
    return 0;
}
'''.replace('ENCODED', values)
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content)
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).with_name('relay_diag.c'))
    generate(parser.parse_args().output)
