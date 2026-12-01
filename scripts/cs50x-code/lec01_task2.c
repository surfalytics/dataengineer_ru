// stdin: 17
// stdin: 5
#include <stdio.h>

int main(void)
{
    int a;
    int b;
    if (scanf("%i %i", &a, &b) != 2 || b == 0)
    {
        return 1;
    }

    printf("%i / %i = %i, remainder %i, exact %.2f\n", a, b, a / b, a % b, (double) a / b);
}
