#include <stdio.h>
#include <stdlib.h>

typedef struct node
{
    int number;
    struct node *next;
} node;

// Разворачиваем список на месте: каждая стрелка начинает смотреть назад
node *reverse(node *list)
{
    node *prev = NULL;
    while (list != NULL)
    {
        node *next = list->next; // запоминаем, пока не потеряли
        list->next = prev;       // разворачиваем стрелку
        prev = list;
        list = next;
    }
    return prev; // бывший последний узел стал первым
}

void print_list(const node *list)
{
    for (const node *ptr = list; ptr != NULL; ptr = ptr->next)
    {
        printf(" %i", ptr->number);
    }
    printf("\n");
}

int main(void)
{
    // Собираем 1 2 3 4: вставляем в начало числа от 4 до 1
    node *list = NULL;
    for (int i = 4; i >= 1; i--)
    {
        node *n = malloc(sizeof(node));
        if (n == NULL)
        {
            return 1;
        }
        n->number = i;
        n->next = list;
        list = n;
    }

    printf("до:   ");
    print_list(list);
    list = reverse(list);
    printf("после:");
    print_list(list);

    while (list != NULL)
    {
        node *next = list->next;
        free(list);
        list = next;
    }
    return 0;
}
