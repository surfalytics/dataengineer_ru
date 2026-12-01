// stdin: 2
// exit: 1
#include <stdio.h>

int main(void)
{
    // Семь «дверей»: значения лежат в массиве подряд
    int numbers[] = {20, 500, 10, 5, 100, 1, 50};
    int n;

    // Читаем число, которое ищем (в курсе для этого есть get_int)
    if (scanf("%d", &n) != 1)
    {
        return 2;
    }

    // Линейный поиск: открываем двери слева направо
    for (int i = 0; i < 7; i++)
    {
        if (numbers[i] == n)
        {
            printf("Found\n");
            return 0;   // 0 значит «успех», программа выходит сразу
        }
    }
    printf("Not found\n");
    return 1;           // не ноль значит «что-то пошло не так»
}
