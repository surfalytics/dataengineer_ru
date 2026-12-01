// stdin: -3
// stdin: 0
// stdin: 2
#include <stdio.h>
#include <stdlib.h>

int get_positive_int(void);
void meow(int n);

int main(void)
{
    int n = get_positive_int();
    meow(n);
}

// Читаем число, пока оно не станет положительным
int get_positive_int(void)
{
    int n;
    do
    {
        if (scanf("%i", &n) != 1)
        {
            printf("no number\n");
            exit(1);
        }
    }
    while (n < 1);
    return n;
}

// Мяукаем n раз
void meow(int n)
{
    for (int i = 0; i < n; i++)
    {
        printf("meow\n");
    }
}
