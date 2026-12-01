// Основы JavaScript из лекции, которые работают без браузера.
// Запуск: node lec08_js_basics.js

// let — «дай переменную»
let counter = 0;
counter = counter + 1;
counter++;
console.log('counter =', counter);

// условие: выглядит как в C
let x = 1, y = 2;
if (x < y) {
    console.log('x меньше y');
} else {
    console.log('x не меньше y');
}

// цикл while: как forever в Scratch, только мы выходим сами
let n = 3;
while (n > 0) {
    console.log('осталось', n);
    n--;
}

// именованная функция и анонимная: результат один
function greet(name) {
    return 'hello, ' + name;
}
const greetAnon = function(name) {
    return `hello, ${name}`;       // шаблонная строка: как f-строка в Python
};
console.log(greet('David'));
console.log(greetAnon('David'));

// функцию можно передать как аргумент: её вызовут позже
function runLater(callback) {
    console.log('обработчик зарегистрирован');
    callback('событие');
}
runLater(function(event) {
    console.log('вызвали позже, пришло:', event);
});

// setInterval: «вызывай эту функцию каждые N миллисекунд» (как blink в лекции)
let visible = true;
let ticks = 0;
const timer = setInterval(function() {
    visible = !visible;
    ticks++;
    console.log('тик', ticks, visible ? 'виден' : 'скрыт');
    if (ticks === 4) {
        clearInterval(timer);       // в браузере blink не останавливается, мы остановим
    }
}, 50);
