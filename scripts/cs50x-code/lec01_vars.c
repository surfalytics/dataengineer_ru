#include <stdio.h>

int main(void)
{
    int counter = 0;

    counter = counter + 1;
    printf("%i\n", counter);

    counter += 1;
    printf("%i\n", counter);

    counter++;
    printf("%i\n", counter);

    counter--;
    printf("%i\n", counter);
}
