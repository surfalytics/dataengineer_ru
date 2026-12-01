#include <stdio.h>

// Сколько раз можно разделить n пополам, пока не останется 0: это худший случай бинарного поиска
static int binary_steps(long n)
{
    int steps = 0;
    while (n > 0)
    {
        n /= 2;
        steps++;
    }
    return steps;
}

int main(void)
{
    long sizes[] = {7, 1000, 2000, 1000000, 1000000000};

    printf("%12s %10s %10s\n", "n", "  линейный", "  бинарный");
    for (int i = 0; i < 5; i++)
    {
        // линейный поиск в худшем случае делает n шагов
        printf("%12ld %10ld %10d\n", sizes[i], sizes[i], binary_steps(sizes[i]));
    }
}
