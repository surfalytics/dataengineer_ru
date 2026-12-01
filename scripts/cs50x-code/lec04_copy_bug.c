// stdin: hi!
#include <ctype.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    char buf[50];
    if (fgets(buf, sizeof buf, stdin) == NULL)
    {
        return 1;
    }
    buf[strcspn(buf, "\n")] = '\0';

    char *s = buf;
    char *t = s; // копируется только адрес

    t[0] = toupper((unsigned char) t[0]);

    printf("s: %s\n", s);
    printf("t: %s\n", t);
    printf("s == t: %i\n", s == t);
    return 0;
}
