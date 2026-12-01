// stdin: Alice
#include <stdio.h>
#include <string.h>

int main(void)
{
    char name[50];   // место для 49 символов и для завершающего '\0'

    if (fgets(name, sizeof name, stdin) == NULL)
    {
        return 1;
    }
    name[strcspn(name, "\n")] = '\0';   // fgets оставляет '\n' в конце: убираем его

    printf("hello, %s\n", name);
}
