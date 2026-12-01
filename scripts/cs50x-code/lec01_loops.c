#include <stdbool.h>
#include <stdio.h>

int main(void)
{
    // while: считаем вниз от 3
    int i = 3;
    while (i > 0)
    {
        printf("meow %i\n", i);
        i--;
    }

    // for: считаем вверх от 0 и не доходим до 3
    for (int j = 0; j < 3; j++)
    {
        printf("woof %i\n", j);
    }

    // бесконечный цикл, из которого выходим через break
    int steps = 0;
    while (true)
    {
        steps++;
        if (steps == 4)
        {
            break;
        }
    }
    printf("steps = %i\n", steps);
}
