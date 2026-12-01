#include <stdio.h>
#include <stdlib.h>

typedef struct node
{
    int number;
    struct node *next;
} node;

// push: новый узел становится вершиной стека (вставка в начало списка)
node *push(node *top, int number)
{
    node *n = malloc(sizeof(node));
    if (n == NULL)
    {
        exit(1);
    }
    n->number = number;
    n->next = top;
    return n;
}

// pop: снимаем вершину, отдаём число и возвращаем новую вершину
node *pop(node *top, int *number)
{
    *number = top->number;
    node *next = top->next;
    free(top);
    return next;
}

int main(void)
{
    node *top = NULL;
    top = push(top, 10);
    top = push(top, 20);
    top = push(top, 30);

    printf("снимаем с вершины:");
    while (top != NULL)
    {
        int value;
        top = pop(top, &value);
        printf(" %i", value);
    }
    printf("\nстек пуст\n");
    return 0;
}
