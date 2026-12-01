// stdin: HI!
// stdin: HI!
#include <stdio.h>
#include <string.h>

// Читает строку без символа новой строки в конце
static void read_line(char *buf, int size)
{
    if (fgets(buf, size, stdin) == NULL)
    {
        buf[0] = '\0';
        return;
    }
    buf[strcspn(buf, "\n")] = '\0';
}

int main(void)
{
    char buf1[50], buf2[50];
    read_line(buf1, sizeof buf1);
    read_line(buf2, sizeof buf2);

    char *s = buf1;
    char *t = buf2;

    printf("s == t:  %s\n", s == t ? "Same" : "Different");
    printf("strcmp:  %s\n", strcmp(s, t) == 0 ? "Same" : "Different");
    printf("apple раньше banana: %i\n", strcmp("apple", "banana") < 0);
    return 0;
}
