#include <stdio.h>

void add_one(int n);

int main(void)
{
    int n = 3;
    add_one(n);
    printf("main: n = %i\n", n);
}

// n здесь — своя переменная: копия того, что передал main
void add_one(int n)
{
    n = n + 1;
    printf("add_one: n = %i\n", n);
}
