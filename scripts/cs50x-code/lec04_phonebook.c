// args: Alice 555-0100
#include <stdio.h>

// Дописывает одну строку в конец phonebook.csv
static int add_row(const char *name, const char *number)
{
    // "a" добавляет в конец, "w" стёрло бы старые записи
    FILE *file = fopen("phonebook.csv", "a");
    if (file == NULL)
    {
        return 1;
    }
    fprintf(file, "%s,%s\n", name, number);
    fclose(file);
    return 0;
}

int main(int argc, char *argv[])
{
    if (argc != 3)
    {
        printf("Usage: ./phonebook NAME NUMBER\n");
        return 1;
    }

    remove("phonebook.csv"); // для демонстрации начинаем с пустого файла

    if (add_row(argv[1], argv[2]) != 0 || add_row("Bob", "555-0101") != 0)
    {
        return 1;
    }

    // Читаем файл целиком и печатаем
    FILE *file = fopen("phonebook.csv", "r");
    if (file == NULL)
    {
        return 1;
    }
    char line[100];
    while (fgets(line, sizeof line, file) != NULL)
    {
        printf("%s", line);
    }
    fclose(file);
    return 0;
}
