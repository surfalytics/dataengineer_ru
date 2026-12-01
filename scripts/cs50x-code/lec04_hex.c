#include <stdio.h>

int main(void)
{
    // Одно число в трёх записях
    int n = 255;
    printf("десятичная: %i\n", n);
    printf("шестнадцатеричная: %x\n", n);
    printf("с префиксом: 0x%x\n", n);
    printf("0x10 это %i\n", 0x10);

    // Цвет: три байта, по два шестнадцатеричных знака на каждый
    int red = 0xFF, green = 0x80, blue = 0x00;
    printf("красный=%i зелёный=%i синий=%i\n", red, green, blue);
    printf("цвет: #%02X%02X%02X\n", red, green, blue);
    return 0;
}
