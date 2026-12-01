// stdin: 1
// stdin: 2
#include <stdio.h>

int main(void)
{
    int x;
    int y;

    // scanf читает два целых числа и кладёт их в x и y
    if (scanf("%i %i", &x, &y) != 2)
    {
        printf("need two integers\n");
        return 1;
    }

    if (x < y)
    {
        printf("x is less than y\n");
    }
    else if (x > y)
    {
        printf("x is greater than y\n");
    }
    else
    {
        printf("x is equal to y\n");
    }
}
