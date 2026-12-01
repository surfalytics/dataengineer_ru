#include <stdio.h>

int main(void)
{
    float f = 1.0f / 3;
    double d = 1.0 / 3;
    printf("float:  %.20f\n", f);
    printf("double: %.20f\n", d);

    printf("0.1 + 0.2 = %.20f\n", 0.1 + 0.2);
    if (0.1 + 0.2 == 0.3)
    {
        printf("equal\n");
    }
    else
    {
        printf("not equal\n");
    }
}
