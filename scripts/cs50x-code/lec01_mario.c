#include <stdio.h>

int main(void)
{
    // ряд из четырёх блоков с вопросом
    for (int i = 0; i < 4; i++)
    {
        printf("?");
    }
    printf("\n");

    // сетка 3 на 3: внешний цикл — ряды, внутренний — колонки
    for (int row = 0; row < 3; row++)
    {
        for (int col = 0; col < 3; col++)
        {
            printf("#");
        }
        printf("\n");
    }
}
