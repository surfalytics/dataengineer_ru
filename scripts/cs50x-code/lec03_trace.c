#include <stdio.h>

static void indent(int depth)
{
    for (int i = 0; i < depth; i++)
    {
        printf("    ");
    }
}

// Та же рекурсивная пирамида, но с записью вызовов
static void draw(int n, int depth)
{
    indent(depth);
    printf("draw(%d) начал работу\n", n);
    if (n <= 0)
    {
        indent(depth);
        printf("базовый случай: рисовать нечего\n");
        return;
    }
    draw(n - 1, depth + 1);
    indent(depth);
    printf("draw(%d) рисует строку, символов: %d\n", n, n);
}

int main(void)
{
    draw(3, 0);
}
