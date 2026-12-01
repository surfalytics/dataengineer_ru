#include <ctype.h>
#include <stdio.h>

#define BUCKETS 26

// Хеш А: первая буква
unsigned int hash_first(const char *word)
{
    return toupper((unsigned char) word[0]) - 'A';
}

// Хеш Б: сумма кодов всех букв по модулю 26
unsigned int hash_sum(const char *word)
{
    unsigned int sum = 0;
    for (int i = 0; word[i] != '\0'; i++)
    {
        sum += (unsigned char) word[i];
    }
    return sum % BUCKETS;
}

// Считаем, сколько слов попало в каждую корзину, и возвращаем длину самой длинной цепочки
int longest_chain(const char *words[], int count, unsigned int (*hash)(const char *))
{
    int sizes[BUCKETS] = {0};
    int longest = 0;
    for (int i = 0; i < count; i++)
    {
        int bucket = hash(words[i]);
        sizes[bucket]++;
        if (sizes[bucket] > longest)
        {
            longest = sizes[bucket];
        }
    }
    return longest;
}

int main(void)
{
    const char *words[] = {"Mario", "Luigi", "Peach", "Link", "Lakitu", "Toad", "Toadette", "Tom", "Daisy", "Yoshi"};
    int count = 10;

    printf("первая буква:  самая длинная цепочка %i\n", longest_chain(words, count, hash_first));
    printf("сумма кодов:   самая длинная цепочка %i\n", longest_chain(words, count, hash_sum));
    return 0;
}
