// stdin: hi!
#include <ctype.h>
#include <stdio.h>
#include <stdlib.h>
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

    // Копия вручную: +1 байт под '\0'
    char *t = malloc(strlen(s) + 1);
    if (t == NULL)
    {
        return 1;
    }
    for (int i = 0, n = strlen(s); i <= n; i++)
    {
        t[i] = s[i];
    }

    // Та же копия одной функцией
    char *u = malloc(strlen(s) + 1);
    if (u == NULL)
    {
        free(t);
        return 1;
    }
    strcpy(u, s);

    if (strlen(t) > 0)
    {
        t[0] = toupper((unsigned char) t[0]);
    }

    printf("s: %s\n", s);
    printf("t: %s\n", t);
    printf("u: %s\n", u);

    free(t);
    free(u);
    return 0;
}
