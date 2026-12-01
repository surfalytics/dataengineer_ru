// output: varies
#include <stdio.h>

int main(void)
{
    int n = 50;
    int *p = &n;

    printf("значение n: %i\n", n);
    printf("адрес n: %p\n", (void *) &n);
    printf("p хранит: %p\n", (void *) p);
    printf("по адресу в p лежит: %i\n", *p);
    printf("размер int: %zu байта, размер указателя: %zu байт\n", sizeof(int), sizeof(p));
    return 0;
}
