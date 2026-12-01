#include <stdio.h>

int index_of_min(int length, int array[]);

int main(void)
{
    int scores[5] = {72, 73, 33, 90, 58};
    int i = index_of_min(5, scores);
    printf("min = %i, index = %i\n", scores[i], i);
}

int index_of_min(int length, int array[])
{
    int best = 0;
    for (int i = 1; i < length; i++)
    {
        if (array[i] < array[best])
        {
            best = i;
        }
    }
    return best;
}
