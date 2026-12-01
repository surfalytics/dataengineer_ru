// stdin: 1
// stdin: 2
// stdin: 3
#include <stdio.h>
#include <stdlib.h>

typedef struct node
{
    int number;
    struct node *next;
} node;

void unload(node *list);

int main(void)
{
    node *list = NULL;

    for (int i = 0; i < 3; i++)
    {
        int value;
        if (scanf("%i", &value) != 1)
        {
            unload(list);
            return 1;
        }

        node *n = malloc(sizeof(node));
        if (n == NULL)
        {
            unload(list);
            return 1;
        }
        n->number = value;
        n->next = list; // новый узел указывает на прежнее начало
        list = n;       // теперь начало списка — новый узел
    }

    for (node *ptr = list; ptr != NULL; ptr = ptr->next)
    {
        printf("%i\n", ptr->number);
    }

    unload(list);
    return 0;
}

void unload(node *list)
{
    node *ptr = list;
    while (ptr != NULL)
    {
        node *next = ptr->next; // запоминаем следующий узел до free
        free(ptr);
        ptr = next;
    }
}
