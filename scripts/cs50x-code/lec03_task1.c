#include <stdio.h>

// Возвращает индекс x в отсортированном массиве a или -1
static int find(const int a[], int n, int x)
{
    int left = 0;
    int right = n - 1;
    while (left <= right)
    {
        int middle = (left + right) / 2;
        if (a[middle] == x)
        {
            return middle;
        }
        if (x < a[middle])
        {
            right = middle - 1;
        }
        else
        {
            left = middle + 1;
        }
    }
    return -1;
}

int main(void)
{
    int primes[] = {2, 3, 5, 7, 11, 13, 17, 19, 23};
    printf("13 -> %d\n", find(primes, 9, 13));
    printf("4 -> %d\n", find(primes, 9, 4));
    printf("2 -> %d\n", find(primes, 9, 2));
}
