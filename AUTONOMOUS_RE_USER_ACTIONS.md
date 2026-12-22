# Действия пользователя

Сейчас помощь пользователя не требуется.

**C649: [проверить заклинание «dark_boiling_blood» целиком в бою порта](AUTONOMOUS_RE_TASK_PLAN.md).**
Предыдущий этап нашёл в коде игры, откуда берётся сила заклинания
«dark_death_mirror», но честно закрылся частично: в данных боя
порта нет записей цели, из которых игра её считает, а выдумывать
величину нельзя, поэтому это заклинание в боевом пути порта пока
не применяется.
Текущий этап берёт другое заклинание, которому такая величина
не нужна: оно отнимает у цели четверть текущего здоровья.
Первый стартовый поиск по сохранённым боям такого каста не нашёл,
а попробовать применить заклинание в живой игре не удалось:
в книге героя такого заклинания не оказалось среди видимых
закладок, поэтому цены и урон снять не получилось и ничего
в порт не вносилось. Проверка показала вероятную причину:
список известных заклинаний в порту берётся не из того места
сейва, которое читает игра, - в нём нет заклинания, которое
герой точно применял в живой игре. Поэтому этап продолжается
другим способом: сначала по всем сейвам разрыв будет точно
установлен, затем список заклинаний прочитают напрямую из
памяти живой игры и только потом сделают один каст с заранее
записанными ожидаемыми ценами и уроном. Если в живой игре
выяснится, что герой этого заклинания просто не знает, этап
честно запишет это и исправит список заклинаний в порту.
Помощь пользователя не нужна: владелец сессии
исправлен на исполняющую сессию, вход в игру идёт штатным
автономным путём; если сессии разойдутся, старт не начнётся и не
потратится. Всего три старта, первый возможный - 2962.
`UA-C023-ATTACH` отложено и необязательно.
[Проверка C649 r1](reviews/review-RE-C649-r1.md) ·

**Постоянное разрешение от 04.12.2026 здесь не применяется.** В другом
уже разрешённом безнадзорном сеансе `default` может штатно закрыть мешающие
GoldenLand, затем DXWnd. Перед каждым закрытием проверить PID, путь и отсутствие
активности оператора; дождаться выхода игры до закрытия DXWnd. При сомнении
или активности не закрывать. При запросе сохранения или неудаче остановиться
и сообщить причину, не отвечать на запрос и не завершать процесс принудительно.
Другие процессы не трогать. Это не разрешение на запуск или обход проверок
простоя, фокуса, владения, STOP и защиты файлов.

[Проверка C648 r1](reviews/review-RE-C648-r1.md) · [Закрытие C648](reviews/archive/RE-C648/closure.json) · [Проверка C647 r2](reviews/review-RE-C647-r2.md) · [Закрытие C647](reviews/archive/RE-C647/closure.json) · [Проверка C647 r1](reviews/review-RE-C647-r1.md) · [Проверка C646 r1](reviews/review-RE-C646-r1.md) · [Закрытие C646](reviews/archive/RE-C646/closure.json) · [Проверка C645 r1](reviews/review-RE-C645-r1.md) · [Закрытие C645](reviews/archive/RE-C645/closure.json) · [Проверка C644 r1](reviews/review-RE-C644-r1.md) · [Закрытие C644](reviews/archive/RE-C644/closure.json) · 
[Проверка C643 r2](reviews/review-RE-C643-r2.md) · [Закрытие C643](reviews/archive/RE-C643/closure.json) · [Проверка C643 r1](reviews/review-RE-C643-r1.md) · 
[Проверка C642 r1](reviews/review-RE-C642-r1.md) · [Проверка C641 r2](reviews/review-RE-C641-r2.md) · [Закрытие C641](reviews/archive/RE-C641/closure.json) · [Проверка C641 r1](reviews/review-RE-C641-r1.md) · [Проверка C640 r2](reviews/review-RE-C640-r2.md) · [Закрытие C640](reviews/archive/RE-C640/closure.json) · [Проверка C639 r2](reviews/review-RE-C639-r2.md) · [Закрытие C639](reviews/archive/RE-C639/closure.json) · [Проверка C639 r1](reviews/review-RE-C639-r1.md) · [Проверка C638 r2](reviews/review-RE-C638-r2.md) · [Закрытие C638](reviews/archive/RE-C638/closure.json) · [Проверка C638 r1](reviews/review-RE-C638-r1.md) · [Проверка C637](reviews/review-RE-C637.md) · [Закрытие C637](reviews/archive/RE-C637/closure.json) · [Проверка C636 r2](reviews/review-RE-C636-r2.md) · [Закрытие C636](reviews/archive/RE-C636/closure.json) · [Проверка C636 r1](reviews/review-RE-C636-r1.md) · [Проверка C635 r2](reviews/review-RE-C635-r2.md) · [Закрытие C635](reviews/archive/RE-C635/closure.json) · [Проверка C635 r1](reviews/review-RE-C635-r1.md) · [Проверка C634 r2](reviews/review-RE-C634-r2.md) · [Закрытие C634](reviews/archive/RE-C634/closure.json) · [Проверка C631](reviews/review-RE-C631.md) · [Закрытие C631](reviews/archive/RE-C631/closure.json) · [Проверка C630 r2](reviews/review-RE-C630-r2.md) · [Закрытие C630](reviews/archive/RE-C630/closure.json) · [Проверка C629](reviews/review-RE-C629.md) · [Закрытие C629](reviews/archive/RE-C629/closure.json) · [Проверка C628](reviews/review-RE-C628.md) · [Закрытие C628](reviews/archive/RE-C628/closure.json) · [Проверка C627](reviews/review-RE-C627.md) · [Закрытие C627](reviews/archive/RE-C627/closure.json) · [Проверка C626](reviews/review-RE-C626.md) · [Закрытие C626](reviews/archive/RE-C626/closure.json) · [Проверка C625 r1](reviews/review-RE-C625-r1.md) · [Закрытие C625](reviews/archive/RE-C625/closure.json) · [Проверка C624 r2](reviews/review-RE-C624-r2.md) · [Закрытие C624](reviews/archive/RE-C624/closure.json) · [Проверка C623 r1](reviews/review-RE-C623-r1.md) · [Закрытие C623](reviews/archive/RE-C623/closure.json) · [Проверка C622 r2](reviews/review-RE-C622-r2.md) · [Закрытие C622](reviews/archive/RE-C622/closure.json) · [Проверка C621 r2](reviews/review-RE-C621-r2.md) · [Закрытие C621](reviews/archive/RE-C621/closure.json) · [Проверка C621 r1](reviews/review-RE-C621-r1.md) · [Проверка C620 r2](reviews/review-RE-C620-r2.md) · [Закрытие C620](reviews/archive/RE-C620/closure.json) · [Проверка C620 r1](reviews/review-RE-C620-r1.md) · [Проверка C619 r3](reviews/review-RE-C619-r3.md) · [Закрытие C619](reviews/archive/RE-C619/closure.json) · [Проверка C619 r2](reviews/review-RE-C619-r2.md) · [Результаты](AUTONOMOUS_RE_RESULTS_RU.md)
