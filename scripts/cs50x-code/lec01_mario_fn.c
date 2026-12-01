#include <stdio.h>

void print_row(int width, char brick);

int main(void)
{
    const int n = 3;   // const: компилятор не даст изменить n
    for (int i = 0; i < n; i++)
    {
        print_row(n, '#');
    }
}

// Печатает один ряд из width кирпичей
void print_row(int width, char brick)
{
    for (int i = 0; i < width; i++)
    {
        printf("%c", brick);
    }
    printf("\n");
}
