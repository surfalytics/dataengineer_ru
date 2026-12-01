#include <stdio.h>
#include <string.h>

int string_length(const char s[]);

int main(void)
{
    char *texts[] = {"HI!", "David", "Привет"};
    for (int i = 0; i < 3; i++)
    {
        printf("%s: свой счёт %i, strlen %zu\n", texts[i], string_length(texts[i]), strlen(texts[i]));
    }
}

int string_length(const char s[])
{
    int n = 0;
    while (s[n] != '\0')
    {
        n++;
    }
    return n;
}
