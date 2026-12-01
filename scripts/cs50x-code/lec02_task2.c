// stdin: Hello CS50 World
#include <ctype.h>
#include <stdio.h>
#include <string.h>

int main(void)
{
    char s[200];
    if (fgets(s, sizeof s, stdin) == NULL)
    {
        return 1;
    }
    s[strcspn(s, "\n")] = '\0'; // убираем перевод строки, который оставил fgets

    int upper = 0;
    int digits = 0;
    for (int i = 0, n = strlen(s); i < n; i++)
    {
        if (isupper(s[i]))
        {
            upper++;
        }
        else if (isdigit(s[i]))
        {
            digits++;
        }
    }
    printf("length = %zu, upper = %i, digits = %i\n", strlen(s), upper, digits);
}
