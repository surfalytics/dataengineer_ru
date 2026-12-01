#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    // Массив из трёх чисел в куче
    int *list = malloc(3 * sizeof(int));
    if (list == NULL)
    {
        return 1;
    }
    list[0] = 1;
    list[1] = 2;
    list[2] = 3;

    // Нужно четыре числа: берём новый блок побольше
    int *tmp = malloc(4 * sizeof(int));
    if (tmp == NULL)
    {
        free(list); // иначе первый блок утечёт
        return 1;
    }

    // Копируем старые числа и добавляем новое
    for (int i = 0; i < 3; i++)
    {
        tmp[i] = list[i];
    }
    tmp[3] = 4;

    // Старый блок больше не нужен. Имя list теперь указывает на новый блок
    free(list);
    list = tmp;

    for (int i = 0; i < 4; i++)
    {
        printf("%i\n", list[i]);
    }

    free(list);
    return 0;
}
