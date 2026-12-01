#include <stdio.h>

int main(void)
{
    char letter = 'A';
    int count = 42;
    long big = 3000000000L;
    float ratio = 0.5f;
    char word[] = "cat";

    printf("char:   %c\n", letter);
    printf("int:    %i\n", count);
    printf("long:   %li\n", big);
    printf("float:  %f\n", ratio);
    printf("string: %s\n", word);
    printf("quote: \" backslash: \\ percent: %%\n");
}
