#include <stdio.h>

#define N 2000

static long selection_comparisons(int a[], int n)
{
    long c = 0;
    for (int i = 0; i < n - 1; i++)
    {
        int smallest = i;
        for (int j = i + 1; j < n; j++)
        {
            c++;
            if (a[j] < a[smallest])
            {
                smallest = j;
            }
        }
        int tmp = a[i];
        a[i] = a[smallest];
        a[smallest] = tmp;
    }
    return c;
}

static long bubble_comparisons(int a[], int n)
{
    long c = 0;
    for (int pass = 1; pass < n; pass++)
    {
        int swaps = 0;
        for (int i = 0; i < n - pass; i++)
        {
            c++;
            if (a[i] > a[i + 1])
            {
                int tmp = a[i];
                a[i] = a[i + 1];
                a[i + 1] = tmp;
                swaps++;
            }
        }
        if (swaps == 0)
        {
            break;
        }
    }
    return c;
}

static long merge_comparisons(int a[], int tmp[], int left, int right)
{
    if (right - left < 2)
    {
        return 0;
    }
    int middle = (left + right) / 2;
    long c = merge_comparisons(a, tmp, left, middle) + merge_comparisons(a, tmp, middle, right);
    int i = left, j = middle, k = left;
    while (i < middle && j < right)
    {
        c++;
        tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
    }
    while (i < middle)
    {
        tmp[k++] = a[i++];
    }
    while (j < right)
    {
        tmp[k++] = a[j++];
    }
    for (k = left; k < right; k++)
    {
        a[k] = tmp[k];
    }
    return c;
}

// Свой простой генератор «случайных» чисел: результат один и тот же на любом компьютере
static unsigned int state = 12345;
static int next_number(void)
{
    state = state * 1103515245u + 12345u;
    return (int) ((state >> 16) % 100000);
}

int main(void)
{
    int original[N], a[N], tmp[N];
    for (int i = 0; i < N; i++)
    {
        original[i] = next_number();
    }

    for (int i = 0; i < N; i++) a[i] = original[i];
    printf("%-18s %10ld\n", "сортировка выбором", selection_comparisons(a, N));

    for (int i = 0; i < N; i++) a[i] = original[i];
    printf("%-18s %10ld\n", "пузырьком", bubble_comparisons(a, N));

    for (int i = 0; i < N; i++) a[i] = original[i];
    printf("%-18s %10ld\n", "слиянием", merge_comparisons(a, tmp, 0, N));
}
