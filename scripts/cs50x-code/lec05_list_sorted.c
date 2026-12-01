// stdin: 2
// stdin: 1
// stdin: 4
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

    for (int i = 0; i < 4; i++)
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
        n->next = NULL;

        if (list == NULL)
        {
            // Случай 1: список пуст
            list = n;
        }
        else if (n->number < list->number)
        {
            // Случай 2: число меньше первого, ставим в начало
            n->next = list;
            list = n;
        }
        else
        {
            for (node *ptr = list; ptr != NULL; ptr = ptr->next)
            {
                if (ptr->next == NULL)
                {
                    // Случай 3: дошли до конца, ставим в конец
                    ptr->next = n;
                    break;
                }
                if (n->number < ptr->next->number)
                {
                    // Случай 4: вставляем между ptr и ptr->next
                    n->next = ptr->next;
                    ptr->next = n;
                    break;
                }
            }
        }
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
        node *next = ptr->next;
        free(ptr);
        ptr = next;
    }
}
