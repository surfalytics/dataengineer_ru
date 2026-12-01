// stdin: Hello, CS50!
#include <ctype.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    char s[100];
    if (fgets(s, sizeof s, stdin) == NULL)
    {
        return 1;
    }

    printf("Before: %s", s);

    // вариант 1: сами правим код символа
    printf("After:  ");
    for (int i = 0, n = strlen(s); i < n; i++)
    {
        if (s[i] >= 'a' && s[i] <= 'z')
        {
            printf("%c", s[i] - ('a' - 'A'));
        }
        else
        {
            printf("%c", s[i]);
        }
    }

    // вариант 2: готовая toupper из ctype.h
    printf("After:  ");
    for (int i = 0, n = strlen(s); i < n; i++)
    {
        printf("%c", toupper(s[i]));
    }
}
