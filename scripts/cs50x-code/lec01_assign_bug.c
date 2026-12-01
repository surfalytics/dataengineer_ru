// expect: compile-error
// file: agree.c
#include <stdio.h>

int main(void)
{
    char c = 'n';
    if (c = 'y')
    {
        printf("Agreed.\n");
    }
}
