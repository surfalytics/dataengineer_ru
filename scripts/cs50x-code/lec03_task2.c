#include <stdio.h>

// Сумма чисел от 1 до n, считаем рекурсией
static int sum_to(int n)
{
    if (n <= 0)   // базовый случай
    {
        return 0;
    }
    return n + sum_to(n - 1);   // рекурсивный случай: задача меньше на единицу
}

int main(void)
{
    printf("sum_to(4) = %d\n", sum_to(4));
    printf("sum_to(10) = %d\n", sum_to(10));
    printf("sum_to(0) = %d\n", sum_to(0));
}
