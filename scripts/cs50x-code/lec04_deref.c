#include <stdio.h>

int main(void)
{
    int n = 50;
    int *p = &n;

    *p = 60; // идём по адресу в p и кладём туда 60
    printf("n = %i\n", n);

    int *q = p; // копируем адрес: теперь q тоже указывает на n
    *q = *q + 1;
    printf("n = %i, *p = %i, *q = %i\n", n, *p, *q);
    printf("p == q: %i\n", p == q);
    return 0;
}
