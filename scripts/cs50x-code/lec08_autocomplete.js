// Автодополнение из лекции без страницы: вместо ul.innerHTML печатаем получившийся HTML.
// Запуск: node lec08_autocomplete.js
const WORDS = ['cab', 'car', 'carry', 'cat', 'cats', 'catsup', 'cattle', 'dog'];

function autocomplete(typed) {
    let html = '';
    if (typed) {
        for (let word of WORDS) {
            if (word.startsWith(typed)) {
                html += `<li>${word}</li>`;
            }
        }
    }
    return html;
}

for (let typed of ['', 'c', 'cats', 'x']) {
    console.log(`'${typed}' -> ${autocomplete(typed)}`);
}
