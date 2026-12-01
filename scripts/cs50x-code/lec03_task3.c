#include <stdio.h>

// Сливает два отсортированных массива в out. Возвращает длину out.
static int merge(const int a[], int na, const int b[], int nb, int out[])
{
    int i = 0;
    int j = 0;
    int k = 0;
    while (i < na && j < nb)
    {
        out[k++] = (a[i] <= b[j]) ? a[i++] : b[j++];
    }
    while (i < na)
    {
        out[k++] = a[i++];
    }
    while (j < nb)
    {
        out[k++] = b[j++];
    }
    return k;
}

int main(void)
{
    int left[] = {1, 3, 4, 6};
    int right[] = {0, 2, 5, 7};
    int out[8];
    int n = merge(left, 4, right, 4, out);
    for (int i = 0; i < n; i++)
    {
        printf("%d%s", out[i], i < n - 1 ? " " : "\n");
    }
}
