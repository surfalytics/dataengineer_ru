#include <stdio.h>

int main(void)
{
    unsigned int n = 1;
    int doublings = 0;

    while (n != 0)
    {
        n *= 2;
        doublings++;
    }
    printf("%i doublings until 0\n", doublings);
}
