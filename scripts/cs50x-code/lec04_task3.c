#include <stdio.h>

// Функция возвращает два результата: кладёт их по адресам min и max
static void min_max(const int *a, int n, int *min, int *max)
{
    *min = a[0];
    *max = a[0];
    for (int i = 1; i < n; i++)
    {
        if (a[i] < *min)
        {
            *min = a[i];
        }
        if (a[i] > *max)
        {
            *max = a[i];
        }
    }
}

int main(void)
{
    int data[] = {7, 3, 9, 1, 4};
    int lo, hi;
    min_max(data, 5, &lo, &hi);
    printf("min = %i, max = %i\n", lo, hi);
    return 0;
}
