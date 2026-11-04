# Iteration1645 — RE-C150 r3 (скриншоты, живой вид и наблюдение выхода — в одном прогоне)

Обзор r2 требовал, чтобы прогон **сохранял**, а не только печатал: скриншоты ходьбы и фаз, текущие
предложенные ответы и получившийся вид/переопределения, и долговечное наблюдение уничтожения root и
возврата mainloop.

## Что сохранено (реальный Win32 ввод, каждый пресс под гейтом foreground)

| фаза | наблюдение |
|---|---|
| walk_mid / walk_settled | скриншоты `window-walk_mid.png`, `window-walk_settled.png`; 49 настоящих нажатий до (103,122) |
| after_p | живой вид: `kind=placed_dialogue`, страница 10082, **reply_keys [10086, 568]**, записей нет |
| after_reply | живой вид: `kind=placed_close`, **state_writes [['soul_povtor', 2.0]]**; статус `placed dialogue: reply closed the conversation and 1 variable write(s): soul_povtor=2` |
| after_reopen | та же страница и те же ответы |
| after_dismiss | статус `PORT_ONLY placed dialogue dismissed` |
| after_quit | `alive_after_quit {before: true, after: false}`, `mainloop_returned: true` |

Шесть PNG (1444×1061) различимы по содержимому: средняя яркость 36,3 при открытом окне диалога против
38,0 без него — то есть это не пустые кадры.

## Исправление harness

Первая попытка зависла: каждый тик сканировал `gc.get_objects()` в поисках `Player`. Объект теперь
кэшируется один раз.

`errors: []`. Продукт не менялся; последний полный прогон 805 OK.
