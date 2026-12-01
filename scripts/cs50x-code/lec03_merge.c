#include <stdio.h>

static int moves = 0;   // сколько раз мы записали элемент при слиянии

static void print_range(const int a[], int from, int to)
{
    printf("[");
    for (int i = from; i < to; i++)
    {
        printf("%d%s", a[i], i < to - 1 ? " " : "");
    }
    printf("]");
}

// Сортирует a[left..right), правая граница не входит. tmp: запасной массив того же размера.
static void merge_sort(int a[], int tmp[], int left, int right)
{
    if (right - left < 2)   // базовый случай: 0 или 1 число уже отсортировано
    {
        return;
    }
    int middle = (left + right) / 2;
    merge_sort(a, tmp, left, middle);    // отсортировать левую половину
    merge_sort(a, tmp, middle, right);   // отсортировать правую половину

    printf("слияние ");
    print_range(a, left, middle);
    printf(" и ");
    print_range(a, middle, right);

    // Слияние: две «руки» показывают на начала половин, берём меньшее
    int i = left;
    int j = middle;
    int k = left;
    while (i < middle && j < right)
    {
        tmp[k++] = (a[i] <= a[j]) ? a[i++] : a[j++];
        moves++;
    }
    while (i < middle)
    {
        tmp[k++] = a[i++];
        moves++;
    }
    while (j < right)
    {
        tmp[k++] = a[j++];
        moves++;
    }
    for (k = left; k < right; k++)
    {
        a[k] = tmp[k];
    }

    printf(" -> ");
    print_range(a, left, right);
    printf("\n");
}

int main(void)
{
    int a[] = {6, 3, 4, 1, 5, 2, 7, 0};
    int tmp[8];
    merge_sort(a, tmp, 0, 8);
    printf("результат: ");
    print_range(a, 0, 8);
    printf("\nзаписей при слиянии: %d (n * log2 n = 8 * 3 = 24)\n", moves);
}
