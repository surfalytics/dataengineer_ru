#include <stdbool.h>
#include <stdio.h>

#define CAPACITY 4

// Очередь и стек: один и тот же массив, разные правила выдачи
typedef struct
{
    int items[CAPACITY];
    int size;
} queue;

typedef struct
{
    int items[CAPACITY];
    int size;
} stack;

bool enqueue(queue *q, int value)
{
    if (q->size == CAPACITY)
    {
        return false;
    }
    q->items[q->size] = value;
    q->size++;
    return true;
}

// Берём первый элемент и сдвигаем остальные влево
bool dequeue(queue *q, int *value)
{
    if (q->size == 0)
    {
        return false;
    }
    *value = q->items[0];
    for (int i = 1; i < q->size; i++)
    {
        q->items[i - 1] = q->items[i];
    }
    q->size--;
    return true;
}

bool push(stack *s, int value)
{
    if (s->size == CAPACITY)
    {
        return false;
    }
    s->items[s->size] = value;
    s->size++;
    return true;
}

// Берём последний элемент: он лежит сверху
bool pop(stack *s, int *value)
{
    if (s->size == 0)
    {
        return false;
    }
    s->size--;
    *value = s->items[s->size];
    return true;
}

int main(void)
{
    queue q = {.size = 0};
    stack s = {.size = 0};
    int numbers[] = {10, 20, 30};

    for (int i = 0; i < 3; i++)
    {
        enqueue(&q, numbers[i]);
        push(&s, numbers[i]);
    }

    int value;
    printf("очередь (FIFO):");
    while (dequeue(&q, &value))
    {
        printf(" %i", value);
    }
    printf("\n");

    printf("стек (LIFO):");
    while (pop(&s, &value))
    {
        printf(" %i", value);
    }
    printf("\n");

    // Размер массива задан заранее, поэтому пятый элемент не помещается
    for (int i = 0; i < CAPACITY; i++)
    {
        push(&s, i);
    }
    if (!push(&s, 99))
    {
        printf("стек полон: 99 не поместилось (CAPACITY = %i)\n", CAPACITY);
    }
    return 0;
}
