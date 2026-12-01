#include <stdio.h>

static void row(int width)
{
    for (int i = 0; i < width; i++)
    {
        printf("#");
    }
    printf("\n");
}

// Пирамида циклом: строка за строкой сверху вниз
static void draw_loop(int n)
{
    for (int i = 0; i < n; i++)
    {
        row(i + 1);
    }
}

// Пирамида рекурсией: пирамида высоты n = пирамида высоты n - 1 и ещё одна строка
static void draw_recursive(int n)
{
    if (n <= 0)   // базовый случай: пирамида высоты 0 пуста
    {
        return;
    }
    draw_recursive(n - 1);   // рекурсивный случай: задача стала меньше
    row(n);
}

int main(void)
{
    printf("цикл:\n");
    draw_loop(4);
    printf("рекурсия:\n");
    draw_recursive(4);
}
