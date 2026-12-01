#include <ctype.h>
#include <stdio.h>

char rotate(char c, int key);
void encrypt(const char text[], int key);

int main(void)
{
    printf("ключ 1:   ");
    encrypt("This is CS50", 1);

    printf("ключ 13:  ");
    encrypt("Hi!", 13);

    printf("ключ 26:  ");
    encrypt("Hi!", 26);

    // расшифровка: вычесть 1 то же самое, что прибавить 25
    printf("назад:    ");
    encrypt("Uijt jt DT50", 25);
}

// сдвигает букву на key мест по кругу, остальные символы не трогает
char rotate(char c, int key)
{
    if (isupper(c))
    {
        return 'A' + (c - 'A' + key) % 26;
    }
    if (islower(c))
    {
        return 'a' + (c - 'a' + key) % 26;
    }
    return c;
}

void encrypt(const char text[], int key)
{
    for (int i = 0; text[i] != '\0'; i++)
    {
        printf("%c", rotate(text[i], key));
    }
    printf("\n");
}
