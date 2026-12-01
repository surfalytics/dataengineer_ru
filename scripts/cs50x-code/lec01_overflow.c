#include <limits.h>
#include <stdio.h>

int main(void)
{
    printf("char:         %zu byte\n", sizeof(char));
    printf("int:          %zu bytes, max %i\n", sizeof(int), INT_MAX);
    printf("unsigned int: %zu bytes, max %u\n", sizeof(unsigned int), UINT_MAX);
    printf("long:         %zu bytes, max %li\n", sizeof(long), LONG_MAX);

    // Удваиваем сумму. unsigned int: поведение при переполнении определено
    unsigned int dollars = 1;
    for (int step = 1; step <= 33; step++)
    {
        dollars *= 2;
        if (step >= 30)
        {
            printf("after %i doublings: %u\n", step, dollars);
        }
    }
}
