#include <stdbool.h>
#include <stdio.h>
#include <stdlib.h>

typedef struct tree_node
{
    int number;
    struct tree_node *left;
    struct tree_node *right;
} tree_node;

// Вставляет число и возвращает корень дерева
tree_node *insert(tree_node *tree, int number)
{
    if (tree == NULL)
    {
        tree_node *n = malloc(sizeof(tree_node));
        if (n == NULL)
        {
            fprintf(stderr, "нет памяти\n");
            exit(1);
        }
        n->number = number;
        n->left = NULL;
        n->right = NULL;
        return n;
    }
    if (number < tree->number)
    {
        tree->left = insert(tree->left, number);
    }
    else if (number > tree->number)
    {
        tree->right = insert(tree->right, number);
    }
    return tree;
}

// Поиск из лекции. Дополнительно печатаем узлы, через которые прошли
bool search(const tree_node *tree, int number)
{
    if (tree == NULL)
    {
        return false;
    }
    printf(" %i", tree->number);
    if (number < tree->number)
    {
        return search(tree->left, number);
    }
    if (number > tree->number)
    {
        return search(tree->right, number);
    }
    return true;
}

int height(const tree_node *tree)
{
    if (tree == NULL)
    {
        return 0;
    }
    int left = height(tree->left);
    int right = height(tree->right);
    return 1 + (left > right ? left : right);
}

void unload(tree_node *tree)
{
    if (tree == NULL)
    {
        return;
    }
    unload(tree->left);
    unload(tree->right);
    free(tree);
}

void report(const tree_node *tree, int number)
{
    printf("ищем %i, путь:", number);
    bool found = search(tree, number);
    printf(" -> %s\n", found ? "найдено" : "нет");
}

int main(void)
{
    // Числа приходят в удачном порядке: дерево получается ровным
    int balanced[] = {4, 2, 6, 1, 3, 5, 7};
    tree_node *tree = NULL;
    for (int i = 0; i < 7; i++)
    {
        tree = insert(tree, balanced[i]);
    }
    printf("высота ровного дерева из 7 чисел: %i\n", height(tree));
    report(tree, 5);
    report(tree, 8);
    unload(tree);

    // Числа приходят по возрастанию: дерево вытягивается в цепочку
    tree = NULL;
    for (int i = 1; i <= 6; i++)
    {
        tree = insert(tree, i);
    }
    printf("высота дерева, когда числа идут по порядку: %i\n", height(tree));
    report(tree, 6);
    unload(tree);
    return 0;
}
