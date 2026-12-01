#include <stdint.h>
#include <stdio.h>

typedef uint8_t BYTE;

// Копирует файл байт за байтом. Возвращает 0, если всё получилось
static int copy_file(const char *from, const char *to)
{
    FILE *src = fopen(from, "rb");
    if (src == NULL)
    {
        return 1;
    }
    FILE *dst = fopen(to, "wb");
    if (dst == NULL)
    {
        fclose(src);
        return 1;
    }

    BYTE b;
    while (fread(&b, sizeof(b), 1, src) != 0)
    {
        fwrite(&b, sizeof(b), 1, dst);
    }

    fclose(dst);
    fclose(src);
    return 0;
}

int main(int argc, char *argv[])
{
    // Как настоящий cp: ./cp откуда куда
    if (argc == 3)
    {
        return copy_file(argv[1], argv[2]);
    }

    // Без аргументов: сами делаем файл и копируем его
    FILE *demo = fopen("source.txt", "w");
    if (demo == NULL)
    {
        return 1;
    }
    fprintf(demo, "Hi!\n");
    fclose(demo);

    if (copy_file("source.txt", "backup.txt") != 0)
    {
        return 1;
    }

    FILE *check = fopen("backup.txt", "rb");
    if (check == NULL)
    {
        return 1;
    }
    int count = 0;
    BYTE b;
    while (fread(&b, sizeof(b), 1, check) != 0)
    {
        printf("байт %i: %i\n", count, b);
        count++;
    }
    fclose(check);
    return 0;
}
