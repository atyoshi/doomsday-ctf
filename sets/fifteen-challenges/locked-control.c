/* A toy control panel with no connections or privileges. */
#include <stdio.h>

int panel_mode(int code) {
    if (code < 20 || code > 27)
        return 0;
    if (code % 7 == 3)
        return 2;
    return 1;
}

int main(void) {
    puts("Panel mode 2 is the calibration setting.");
    return 0;
}
