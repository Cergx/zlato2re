# Действия пользователя

Сейчас помощь пользователя не требуется.
**C651: [проверить другое заклинание героя целиком в бою порта](AUTONOMOUS_RE_TASK_PLAN.md).**
Предыдущий этап закрылся частично, но честно и полезно: живой игрой
точно установлено, что герой заклинание «dark_boiling_blood» просто
не знает - ни у одного из десяти сохранённых героев его в книге нет,
а вот заклинание-зеркало, которое герой точно применял, в списке
есть, значит чтение списка верное. Заодно исправлен список
заклинаний в порту: раньше он брался не из того места сейва и
показывал неверные заклинания, теперь совпадает с живой игрой.
Новый этап берёт другое заклинание из уже проверенного списка
героя (всего их 25), сначала смотрит сохранённые записи боёв, а если
там такого каста нет - один раз применяет его в живой игре штатным
путём и сверяет цены и эффект с портом. Помощь пользователя не
нужна: если владелец сессии и исполняющая сессия разойдутся, старт
не начнётся и не потратится. Всего шесть стартов, первый возможный - 2966.
[Проверка C650](reviews/review-RE-C650.md) · [Закрытие C650](reviews/archive/RE-C650/closure.json) ·

**C650: [проверить заклинание «dark_boiling_blood» целиком в бою порта](AUTONOMOUS_RE_TASK_PLAN.md).**
Предыдущий этап закрылся частично: цены и урон этого заклинания
так и не были сняты с живой игры. Сначала в книге героя его не
нашлось среди видимых закладок, затем игра не получала фокус
окна, а в последней попытке игра сама стала активным окном
раньше, чем был отправлен первый щелчок, поэтому попытка честно
остановлена до ввода и ничего не доказала о самом заклинании.
При этом точно установлено: в книге заклинаний порта список
известных заклинаний берётся не из того места сейва, которое
читает игра, - в нём нет заклинания, которое герой точно
применял в живой игре. Новый этап повторяет каст штатным путём,
который в тот же день уже успешно открывал книгу героя: фокус
окна в этом разрешённом автономном режиме не запрещён, а саму
закладку найдут по списку заклинаний в памяти живой игры, а не
по картинке. Ожидаемые цены (13/20) и урон (четверть текущего
здоровья цели) записаны заранее; если в живой игре выяснится,
что герой этого заклинания просто не знает, этап честно запишет
это и исправит список заклинаний в порту. Помощь пользователя
не нужна: если владелец сессии и исполняющая сессия разойдутся,
старт не начнётся и не потратится. Всего шесть стартов,
первый возможный - 2965.
`UA-C023-ATTACH` отложено и необязательно.
[Проверка C649 r3](reviews/review-RE-C649-r3.md) · [Закрытие C649](reviews/archive/RE-C649/closure.json) ·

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
