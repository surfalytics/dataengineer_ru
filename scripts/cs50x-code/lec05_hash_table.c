#include <ctype.h>
#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define BUCKETS 26

typedef struct entry
{
    char name[16];
    char phone[16];
    struct entry *next;
} entry;

// Таблица: 26 корзин, в каждой начало связного списка. Глобальный массив стартует с NULL
entry *table[BUCKETS];

// Хеш из лекции: номер первой буквы, A = 0, Z = 25
unsigned int hash(const char *name)
{
    return toupper((unsigned char) name[0]) - 'A';
}

// Хеш по первым трём буквам: 26 * 26 * 26 = 17576 корзин
unsigned int hash3(const char *name)
{
    unsigned int h = 0;
    int i = 0;
    for (; i < 3 && name[i] != '\0'; i++)
    {
        h = h * 26 + (toupper((unsigned char) name[i]) - 'A');
    }
    for (; i < 3; i++)
    {
        h = h * 26;
    }
    return h;
}

void insert(const char *name, const char *phone)
{
    entry *e = malloc(sizeof(entry));
    if (e == NULL)
    {
        exit(1);
    }
    snprintf(e->name, sizeof(e->name), "%s", name);
    snprintf(e->phone, sizeof(e->phone), "%s", phone);
    unsigned int index = hash(name);
    e->next = table[index]; // новая запись встаёт в начало цепочки
    table[index] = e;
}

const char *lookup(const char *name, int *steps)
{
    *steps = 0;
    for (entry *p = table[hash(name)]; p != NULL; p = p->next)
    {
        (*steps)++;
        if (strcmp(p->name, name) == 0)
        {
            return p->phone;
        }
    }
    return NULL;
}

int main(void)
{
    const char *names[] = {"Mario", "Luigi", "Peach", "Lakitu", "Link", "Toad", "Toadette", "Tom"};
    for (int i = 0; i < 8; i++)
    {
        char phone[16];
        snprintf(phone, sizeof(phone), "555-01%02i", i);
        insert(names[i], phone);
    }

    int used = 0;
    int longest = 0;
    for (int b = 0; b < BUCKETS; b++)
    {
        if (table[b] == NULL)
        {
            continue;
        }
        used++;
        int length = 0;
        printf("%c:", 'A' + b);
        for (entry *p = table[b]; p != NULL; p = p->next)
        {
            printf(" %s", p->name);
            length++;
        }
        printf("\n");
        if (length > longest)
        {
            longest = length;
        }
    }
    printf("занято корзин: %i из %i, самая длинная цепочка: %i\n", used, BUCKETS, longest);

    const char *queries[] = {"Peach", "Luigi", "Daisy"};
    for (int i = 0; i < 3; i++)
    {
        int steps;
        const char *phone = lookup(queries[i], &steps);
        printf("%s: %s, шагов по цепочке: %i\n", queries[i], phone != NULL ? phone : "нет в таблице", steps);
    }

    // Те же имена с хешем по трём буквам
    static bool seen[17576];
    int used3 = 0;
    for (int i = 0; i < 8; i++)
    {
        unsigned int h = hash3(names[i]);
        if (!seen[h])
        {
            seen[h] = true;
            used3++;
        }
    }
    printf("хеш по трём буквам: занято корзин %i из 17576, коллизия осталась\n", used3);

    for (int b = 0; b < BUCKETS; b++)
    {
        entry *p = table[b];
        while (p != NULL)
        {
            entry *next = p->next;
            free(p);
            p = next;
        }
    }
    return 0;
}
