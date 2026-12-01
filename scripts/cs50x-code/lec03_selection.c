#include <stdio.h>

static void print_array(const int a[], int n)
{
    for (int i = 0; i < n; i++)
    {
        printf("%d%s", a[i], i < n - 1 ? " " : "");
    }
}

// Сортировка выбором. Возвращает число сравнений.
static int selection_sort(int a[], int n, int verbose)
{
    int comparisons = 0;
    for (int i = 0; i < n - 1; i++)
    {
        int smallest = i;   // индекс самого маленького из виденных
        for (int j = i + 1; j < n; j++)
        {
            comparisons++;
            if (a[j] < a[smallest])
            {
                smallest = j;
            }
        }
        int tmp = a[i];     // обмен: самое маленькое встаёт на место i
        a[i] = a[smallest];
        a[smallest] = tmp;

        if (verbose)
        {
            printf("после прохода %d: ", i + 1);
            print_array(a, n);
            printf("\n");
        }
    }
    return comparisons;
}

int main(void)
{
    int a[] = {7, 2, 5, 4, 1, 6, 0, 3};
    int c = selection_sort(a, 8, 1);
    printf("сравнений: %d\n", c);

    int sorted[] = {0, 1, 2, 3, 4, 5, 6, 7};
    printf("уже отсортированный массив, сравнений: %d\n", selection_sort(sorted, 8, 0));
}
