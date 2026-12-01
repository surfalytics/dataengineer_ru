// stdin: Bob
// stdin: Dan
#include <stdio.h>
#include <string.h>

// Своя запись: имя и номер лежат вместе
typedef struct
{
    const char *name;
    const char *number;   // номер телефона хранится строкой: в нём есть «+» и дефисы
} person;

int main(void)
{
    person people[] = {
        {"Ann", "+1-555-0101"},
        {"Bob", "+1-555-0102"},
        {"Carl", "+1-555-0103"},
    };
    int count = sizeof people / sizeof people[0];   // без «магического числа» 3

    char name[50];
    while (fgets(name, sizeof name, stdin) != NULL)
    {
        name[strcspn(name, "\n")] = '\0';

        int found = 0;
        for (int i = 0; i < count; i++)
        {
            if (strcmp(people[i].name, name) == 0)   // точка достаёт поле записи
            {
                printf("%s: %s\n", name, people[i].number);
                found = 1;
                break;
            }
        }
        if (!found)
        {
            printf("%s: not found\n", name);
        }
    }
}
