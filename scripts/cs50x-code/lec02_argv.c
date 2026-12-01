// args: David Malan
// output: varies
#include <stdio.h>

int main(int argc, char *argv[])
{
    for (int i = 0; i < argc; i++)
    {
        printf("argv[%i] = %s\n", i, argv[i]);
    }
}
