// stdin: hello, world
// cflags: -fsanitize=address -g
// exit: any
// output: varies
#include <stdio.h>

int main(void)
{
    char s[4]; // место на три символа и '\0'
    scanf("%s", s);
    printf("s: %s\n", s);
    return 0;
}
