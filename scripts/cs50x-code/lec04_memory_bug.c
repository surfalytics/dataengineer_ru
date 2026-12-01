// cflags: -fsanitize=address -g
// exit: any
// output: varies
#include <stdio.h>
#include <stdlib.h>

int main(void)
{
    int *x = malloc(3 * sizeof(int));
    x[1] = 72;
    x[2] = 73;
    x[3] = 33; // элемента с номером 3 нет
    printf("%i %i\n", x[1], x[2]);
}
