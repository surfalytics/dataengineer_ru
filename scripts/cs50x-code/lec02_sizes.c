#include <stdbool.h>
#include <stdio.h>

int main(void)
{
    printf("bool   %zu\n", sizeof(bool));
    printf("char   %zu\n", sizeof(char));
    printf("int    %zu\n", sizeof(int));
    printf("float  %zu\n", sizeof(float));
    printf("long   %zu\n", sizeof(long));
    printf("double %zu\n", sizeof(double));

    int scores[3] = {72, 73, 33};
    printf("scores целиком: %zu байт\n", sizeof scores);

    // расстояние в байтах между соседними элементами
    long step = (char *) &scores[1] - (char *) &scores[0];
    printf("шаг между элементами: %li байта\n", step);
}
