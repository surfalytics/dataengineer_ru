#include <stdio.h>

static void print_array(const int a[], int n)
{
    for (int i = 0; i < n; i++)
    {
        printf("%d%s", a[i], i < n - 1 ? " " : "");
    }
}

// Сортировка пузырьком. Возвращает число сравнений.
static int bubble_sort(int a[], int n, int verbose)
{
    int comparisons = 0;
    for (int pass = 1; pass < n; pass++)
    {
        int swaps = 0;
        // справа уже стоят pass - 1 самых больших, их не трогаем
        for (int i = 0; i < n - pass; i++)
        {
            comparisons++;
            if (a[i] > a[i + 1])
            {
                int tmp = a[i];
                a[i] = a[i + 1];
                a[i + 1] = tmp;
                swaps++;
            }
        }
        if (verbose)
        {
            printf("проход %d (обменов: %d): ", pass, swaps);
            print_array(a, n);
            printf("\n");
        }
        if (swaps == 0)
        {
            break;   // обменов не было: массив уже отсортирован
        }
    }
    return comparisons;
}

int main(void)
{
    int a[] = {7, 2, 5, 4, 1, 6, 0, 3};
    int c = bubble_sort(a, 8, 1);
    printf("сравнений: %d\n", c);

    int sorted[] = {0, 1, 2, 3, 4, 5, 6, 7};
    printf("уже отсортированный массив:\n");
    c = bubble_sort(sorted, 8, 1);
    printf("сравнений: %d\n", c);
}
