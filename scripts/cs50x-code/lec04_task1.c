#include <stdio.h>

// Длина строки без индексов: идём указателем до '\0'
static int my_strlen(const char *s)
{
    const char *p = s;
    while (*p != '\0')
    {
        p++;
    }
    return (int) (p - s);
}

int main(void)
{
    printf("%i\n", my_strlen("hello"));
    printf("%i\n", my_strlen(""));
    printf("%i\n", my_strlen("CS50 memory"));
    return 0;
}
