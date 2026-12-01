// stdin: thimble
#include <stdio.h>
#include <string.h>

int main(void)
{
    const char *strings[] = {"battleship", "boot", "cannon", "iron", "thimble", "top hat"};
    int count = sizeof strings / sizeof strings[0];   // число элементов считает компилятор

    char word[50];
    if (fgets(word, sizeof word, stdin) == NULL)
    {
        return 1;
    }
    word[strcspn(word, "\n")] = '\0';   // убираем '\n' в конце

    int found_by_equals = -1;
    int found_by_strcmp = -1;
    for (int i = 0; i < count; i++)
    {
        if (strings[i] == word)   // сравниваем адреса, а не буквы
        {
            found_by_equals = i;
        }
        if (strcmp(strings[i], word) == 0)   // сравниваем символ за символом
        {
            found_by_strcmp = i;
        }
    }
    printf("== нашёл индекс: %d\n", found_by_equals);
    printf("strcmp нашёл индекс: %d\n", found_by_strcmp);

    // strcmp отвечает «меньше / равно / больше»; печатаем только знак
    int r = strcmp("apple", "banana");
    printf("apple и banana: %d\n", (r > 0) - (r < 0));
    r = strcmp("banana", "banana");
    printf("banana и banana: %d\n", (r > 0) - (r < 0));
    r = strcmp("cherry", "banana");
    printf("cherry и banana: %d\n", (r > 0) - (r < 0));
}
