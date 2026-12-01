// output: varies
#include <stdio.h>
#include <stdlib.h>

int counter = 7; // глобальная переменная

int main(void)
{
    int local = 1;                    // локальная: стек
    int *dynamic = malloc(sizeof(int)); // malloc: куча
    if (dynamic == NULL)
    {
        return 1;
    }

    printf("код функции main:    %p\n", (void *) main);
    printf("глобальная counter:  %p\n", (void *) &counter);
    printf("блок из malloc:      %p\n", (void *) dynamic);
    printf("локальная local:     %p\n", (void *) &local);

    free(dynamic);
    return 0;
}
