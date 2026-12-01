// stdin: Y
#include <stdio.h>

int main(void)
{
    char c;

    // пробел перед %c пропускает пробелы и переводы строки
    if (scanf(" %c", &c) != 1)
    {
        return 1;
    }

    if (c == 'Y' || c == 'y')
    {
        printf("Agreed.\n");
    }
    else
    {
        printf("Not agreed.\n");
    }
}
