# Действия пользователя

Сейчас помощь пользователя не требуется.

**C645: [механизм влияния парных предметов из сумки на характеристики, проверки в игре](AUTONOMOUS_RE_TASK_PLAN.md).**
Предыдущий этап завершён частично: проверками в игре доказано, что
предмет 297 из сумки влияет на характеристики ровно тогда, когда
предмет 381 надет, а сам 381 при этом не влияет; уровень и параметры
героя на это не влияют. Но почему так происходит, пока не доказано,
поэтому порт пока не исправлен. Следующий этап: сначала найти в игре
сам механизм этого парного чтения предметов, затем заранее записанными
проверками (оба предмета надеты; надеты наоборот) подтвердить его
свежим запуском в игре; порт менять только при полном совпадении.
Помощь пользователя не нужна: владелец сессии исправлен на исполняющую
сессию, вход в игру идёт штатным автономным путём; если сессии
разойдутся, старт не начнётся и не потратится. Всего шесть стартов,
первый возможный - 2956. `UA-C023-ATTACH` отложено и необязательно.

**Постоянное разрешение от 04.12.2026 здесь не применяется.** В другом
уже разрешённом безнадзорном сеансе `default` может штатно закрыть мешающие
GoldenLand, затем DXWnd. Перед каждым закрытием проверить PID, путь и отсутствие
активности оператора; дождаться выхода игры до закрытия DXWnd. При сомнении
или активности не закрывать. При запросе сохранения или неудаче остановиться
и сообщить причину, не отвечать на запрос и не завершать процесс принудительно.
Другие процессы не трогать. Это не разрешение на запуск или обход проверок
простоя, фокуса, владения, STOP и защиты файлов.

[Проверка C644 r1](reviews/review-RE-C644-r1.md) · [Закрытие C644](reviews/archive/RE-C644/closure.json) · 
[Проверка C643 r2](reviews/review-RE-C643-r2.md) · [Закрытие C643](reviews/archive/RE-C643/closure.json) · [Проверка C643 r1](reviews/review-RE-C643-r1.md) · 
[Проверка C642 r1](reviews/review-RE-C642-r1.md) · [Проверка C641 r2](reviews/review-RE-C641-r2.md) · [Закрытие C641](reviews/archive/RE-C641/closure.json) · [Проверка C641 r1](reviews/review-RE-C641-r1.md) · [Проверка C640 r2](reviews/review-RE-C640-r2.md) · [Закрытие C640](reviews/archive/RE-C640/closure.json) · [Проверка C639 r2](reviews/review-RE-C639-r2.md) · [Закрытие C639](reviews/archive/RE-C639/closure.json) · [Проверка C639 r1](reviews/review-RE-C639-r1.md) · [Проверка C638 r2](reviews/review-RE-C638-r2.md) · [Закрытие C638](reviews/archive/RE-C638/closure.json) · [Проверка C638 r1](reviews/review-RE-C638-r1.md) · [Проверка C637](reviews/review-RE-C637.md) · [Закрытие C637](reviews/archive/RE-C637/closure.json) · [Проверка C636 r2](reviews/review-RE-C636-r2.md) · [Закрытие C636](reviews/archive/RE-C636/closure.json) · [Проверка C636 r1](reviews/review-RE-C636-r1.md) · [Проверка C635 r2](reviews/review-RE-C635-r2.md) · [Закрытие C635](reviews/archive/RE-C635/closure.json) · [Проверка C635 r1](reviews/review-RE-C635-r1.md) · [Проверка C634 r2](reviews/review-RE-C634-r2.md) · [Закрытие C634](reviews/archive/RE-C634/closure.json) · [Проверка C631](reviews/review-RE-C631.md) · [Закрытие C631](reviews/archive/RE-C631/closure.json) · [Проверка C630 r2](reviews/review-RE-C630-r2.md) · [Закрытие C630](reviews/archive/RE-C630/closure.json) · [Проверка C629](reviews/review-RE-C629.md) · [Закрытие C629](reviews/archive/RE-C629/closure.json) · [Проверка C628](reviews/review-RE-C628.md) · [Закрытие C628](reviews/archive/RE-C628/closure.json) · [Проверка C627](reviews/review-RE-C627.md) · [Закрытие C627](reviews/archive/RE-C627/closure.json) · [Проверка C626](reviews/review-RE-C626.md) · [Закрытие C626](reviews/archive/RE-C626/closure.json) · [Проверка C625 r1](reviews/review-RE-C625-r1.md) · [Закрытие C625](reviews/archive/RE-C625/closure.json) · [Проверка C624 r2](reviews/review-RE-C624-r2.md) · [Закрытие C624](reviews/archive/RE-C624/closure.json) · [Проверка C623 r1](reviews/review-RE-C623-r1.md) · [Закрытие C623](reviews/archive/RE-C623/closure.json) · [Проверка C622 r2](reviews/review-RE-C622-r2.md) · [Закрытие C622](reviews/archive/RE-C622/closure.json) · [Проверка C621 r2](reviews/review-RE-C621-r2.md) · [Закрытие C621](reviews/archive/RE-C621/closure.json) · [Проверка C621 r1](reviews/review-RE-C621-r1.md) · [Проверка C620 r2](reviews/review-RE-C620-r2.md) · [Закрытие C620](reviews/archive/RE-C620/closure.json) · [Проверка C620 r1](reviews/review-RE-C620-r1.md) · [Проверка C619 r3](reviews/review-RE-C619-r3.md) · [Закрытие C619](reviews/archive/RE-C619/closure.json) · [Проверка C619 r2](reviews/review-RE-C619-r2.md) · [Результаты](AUTONOMOUS_RE_RESULTS_RU.md)
