// stdin: 7
// stdin: 2
#include <stdio.h>

int main(void)
{
    int x;
    int y;
    if (scanf("%i %i", &x, &y) != 2 || y == 0)
    {
        printf("need two integers, y is not 0\n");
        return 1;
    }

    printf("%i / %i = %i\n", x, y, x / y);                    // целое деление
    printf("%i %% %i = %i\n", x, y, x % y);                   // остаток
    printf("(float) %i / %i = %f\n", x, y, (float) x / y);    // приведение типа
    printf("(float) (%i / %i) = %f\n", x, y, (float) (x / y)); // слишком поздно
}
