#include <stdbool.h>
#include <stdio.h>

// Бинарный поиск. Массив a обязан быть отсортирован по возрастанию.
static bool binary_search(const int a[], int n, int x)
{
    int left = 0;
    int right = n - 1;
    int step = 0;

    while (left <= right)   // пока остались «двери»
    {
        int middle = (left + right) / 2;
        step++;
        printf("  шаг %d: смотрим a[%d] = %d\n", step, middle, a[middle]);

        if (a[middle] == x)
        {
            return true;
        }
        else if (x < a[middle])
        {
            right = middle - 1;   // идём в левую половину
        }
        else
        {
            left = middle + 1;    // идём в правую половину
        }
    }
    return false;   // двери кончились
}

int main(void)
{
    int sorted[] = {1, 5, 10, 20, 50, 100, 500};
    printf("Ищем 50 в отсортированном массиве:\n");
    printf("  результат: %s\n", binary_search(sorted, 7, 50) ? "найдено" : "не найдено");
    printf("Ищем 2 в отсортированном массиве:\n");
    printf("  результат: %s\n", binary_search(sorted, 7, 2) ? "найдено" : "не найдено");

    int random_order[] = {20, 500, 10, 5, 100, 1, 50};
    printf("Ищем 100 в неотсортированном массиве (оно там есть):\n");
    printf("  результат: %s\n", binary_search(random_order, 7, 100) ? "найдено" : "не найдено");
}
