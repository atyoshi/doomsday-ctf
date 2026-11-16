#define _GNU_SOURCE
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/prctl.h>
#include <unistd.h>

#include "payloads.h"

static int seed_mapping(const char *name, void *address,
                        const unsigned char *payload, size_t size)
{
    unsigned char *page = mmap(address, 4096, PROT_READ | PROT_WRITE,
                               MAP_PRIVATE | MAP_ANONYMOUS | MAP_FIXED_NOREPLACE, -1, 0);
    if (page == MAP_FAILED || page != address) {
        perror("mmap");
        return -1;
    }
    if (prctl(PR_SET_NAME, name, 0, 0, 0) != 0) {
        perror("prctl");
        return -1;
    }
    for (size_t index = 0; index < size; ++index)
        page[index] = payload[index] ^ 0xa7;
#ifdef NATIVE_SMOKE_TEST
    FILE *output = fopen(name, "wb");
    if (output == NULL)
        return -1;
    size_t written = fwrite(page, 1, 4096, output);
    if (fclose(output) != 0 || written != 4096)
        return -1;
#endif
    return 0;
}

static pid_t start(const char *name, void *address,
                 const unsigned char *payload, size_t size)
{
    int ready[2];
    if (pipe(ready) != 0)
        return -1;
    pid_t child = fork();
    if (child == 0) {
        close(ready[0]);
        if (seed_mapping(name, address, payload, size) != 0)
            _exit(1);
        if (write(ready[1], "1", 1) != 1)
            _exit(1);
        close(ready[1]);
        for (;;)
            pause();
    }
    close(ready[1]);
    char token = 0;
    if (child < 0) {
        close(ready[0]);
        return -1;
    }
    int result = read(ready[0], &token, 1) == 1 && token == '1';
    close(ready[0]);
    return result ? child : -1;
}

int main(void)
{
    pid_t ingest_pid = start("ssh_ingest", (void *)0x42420000, ingest, sizeof(ingest));
    pid_t triage_pid = start("ssh_triage", (void *)0x43430000, triage, sizeof(triage));
    if (ingest_pid < 0 || triage_pid < 0) {
        puts("CTF_MEMORY_FAILED");
    } else {
        printf("CTF_MEMORY_READY %d %d\n", ingest_pid, triage_pid);
    }
    fflush(stdout);
    for (;;)
        pause();
}
