#include <stdio.h>
#include <stdlib.h>

#define ALPHABET 26

// Узел trie: по одному указателю на каждую букву и поле «слово заканчивается здесь»
typedef struct trie
{
    struct trie *children[ALPHABET];
    const char *phone; // NULL: здесь слово не заканчивается
} trie;

static int node_count = 0;

trie *new_node(void)
{
    trie *t = calloc(1, sizeof(trie)); // calloc обнуляет память: все указатели NULL
    if (t == NULL)
    {
        exit(1);
    }
    node_count++;
    return t;
}

// Слова только из строчных латинских букв
void insert(trie *root, const char *word, const char *phone)
{
    trie *cur = root;
    for (int i = 0; word[i] != '\0'; i++)
    {
        int index = word[i] - 'a';
        if (cur->children[index] == NULL)
        {
            cur->children[index] = new_node();
        }
        cur = cur->children[index];
    }
    cur->phone = phone;
}

const char *search(const trie *root, const char *word, int *steps)
{
    *steps = 0;
    const trie *cur = root;
    for (int i = 0; word[i] != '\0'; i++)
    {
        cur = cur->children[word[i] - 'a'];
        if (cur == NULL)
        {
            return NULL;
        }
        (*steps)++;
    }
    return cur->phone;
}

void unload(trie *t)
{
    for (int i = 0; i < ALPHABET; i++)
    {
        if (t->children[i] != NULL)
        {
            unload(t->children[i]);
        }
    }
    free(t);
}

int main(void)
{
    trie *root = new_node();
    insert(root, "toad", "555-0101");
    insert(root, "toadette", "555-0102");
    insert(root, "tom", "555-0103");

    printf("узлов в дереве: %i, размер одного узла: %zu байт\n", node_count, sizeof(trie));

    const char *queries[] = {"toad", "toadette", "tom", "to", "tomas"};
    for (int i = 0; i < 5; i++)
    {
        int steps;
        const char *phone = search(root, queries[i], &steps);
        printf("%s: %s, шагов: %i\n", queries[i], phone != NULL ? phone : "нет", steps);
    }

    unload(root);
    return 0;
}
