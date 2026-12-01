// stdin: 50
#include <stdio.h>

int main(void)
{
    int numbers[] = {20, 500, 10, 5, 100, 1, 50};
    int n;

    if (scanf("%d", &n) != 1)
    {
        return 2;
    }

    for (int i = 0; i < 7; i++)
    {
        if (numbers[i] == n)
        {
            printf("Found\n");   // нет return: цикл идёт дальше, а потом печатается и вторая строка
        }
    }
    printf("Not found\n");
}
