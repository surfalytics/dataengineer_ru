// output: varies
#include <stdio.h>

int main(void)
{
    char *s = "HI!";

    printf("s:     %p\n", (void *) s);
    for (int i = 0; i < 4; i++)
    {
        printf("&s[%i]: %p\n", i, (void *) &s[i]);
    }
    return 0;
}
