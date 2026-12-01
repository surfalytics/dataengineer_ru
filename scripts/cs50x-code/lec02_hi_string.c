#include <stdio.h>

int main(void)
{
    char s[] = "HI!";

    printf("%s\n", s);
    printf("%c%c%c\n", s[0], s[1], s[2]);
    printf("%i %i %i %i\n", s[0], s[1], s[2], s[3]);
    printf("sizeof s = %zu\n", sizeof s);

    // массив строк: строка в нём сама является массивом символов
    char *words[2] = {"HI!", "BYE!"};
    printf("%s %s\n", words[0], words[1]);
    printf("%c%c%c%c\n", words[1][0], words[1][1], words[1][2], words[1][3]);
}
