// Ошибка на единицу: цикл печатает четыре решётки вместо трёх
#include <stdio.h>

int main(void)
{
    for (int i = 0; i <= 3; i++)
    {
        printf("i is %i\n", i); // временная печать для отладки
        printf("#\n");
    }
}
