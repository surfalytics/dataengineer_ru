#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *x = malloc(sizeof(int)); // у x есть то, на что он указывает
    int *y = NULL;                // y пока никуда не указывает
    if (x == NULL)
    {
        return 1;
    }

    *x = 42;
    // *y = 13;  // так нельзя: у y нет значения, на которое можно перейти

    y = x;       // теперь y указывает на то же место, что и x
    *y = 13;

    printf("*x = %i, *y = %i\n", *x, *y);
    free(x);
    return 0;
}
