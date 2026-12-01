#include <stdio.h>
#include <string.h>

static void swap_char(char *a, char *b)
{
    char tmp = *a;
    *a = *b;
    *b = tmp;
}

// Разворачивает строку на месте: меняем символы с краёв к середине
static void reverse(char *s)
{
    if (*s == '\0')
    {
        return;
    }
    char *left = s;
    char *right = s + strlen(s) - 1;
    while (left < right)
    {
        swap_char(left, right);
        left++;
        right--;
    }
}

int main(void)
{
    char word[] = "memory"; // массив, а не char *: литерал менять нельзя
    printf("%s\n", word);
    reverse(word);
    printf("%s\n", word);
    return 0;
}
