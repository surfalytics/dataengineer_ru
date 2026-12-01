// stdin: 3
#include <stdio.h>

void print_column(int height);

int main(void)
{
    int h;
    if (scanf("%i", &h) != 1)
    {
        return 1;
    }
    print_column(h);
}

void print_column(int height)
{
    for (int i = 0; i < height; i++)
    {
        printf("#\n");
    }
}
