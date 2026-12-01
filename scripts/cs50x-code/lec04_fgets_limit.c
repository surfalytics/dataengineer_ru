// stdin: abcdefgh
#include <stdio.h>
#include <string.h>

int main(void)
{
    char buf[4]; // три символа и '\0'
    if (fgets(buf, sizeof buf, stdin) == NULL)
    {
        return 1;
    }
    printf("прочитано: %s\n", buf);
    printf("длина: %zu\n", strlen(buf));
    return 0;
}
