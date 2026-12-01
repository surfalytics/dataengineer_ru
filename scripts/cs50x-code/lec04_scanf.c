// stdin: 50
#include <stdio.h>

int main(void)
{
    int n;
    if (scanf("%i", &n) != 1) // scanf кладёт число по адресу n
    {
        printf("это не число\n");
        return 1;
    }
    printf("n: %i\n", n);
    return 0;
}
