// output: varies
#include <stdio.h>

int main(void)
{
    int scores[8]; // ничего не записали
    for (int i = 0; i < 8; i++)
    {
        printf("%i ", scores[i]);
    }
    printf("\n");

    int zeros[8] = {0}; // явно обнулили
    for (int i = 0; i < 8; i++)
    {
        printf("%i ", zeros[i]);
    }
    printf("\n");
    return 0;
}
