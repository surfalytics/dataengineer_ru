#include <stdio.h>

int main(void)
{
    char *s = "HI!";

    // Квадратные скобки и арифметика указателей дают одно и то же
    printf("%c %c %c\n", s[0], s[1], s[2]);
    printf("%c %c %c\n", *s, *(s + 1), *(s + 2));

    // Строка начинается там, куда мы указали
    printf("%s\n", s);
    printf("%s\n", s + 1);
    printf("%s\n", s + 2);

    printf("между &s[3] и &s[0]: %li байта\n", (long) (&s[3] - &s[0]));
    printf("s[3] как число: %i\n", s[3]);
    return 0;
}
