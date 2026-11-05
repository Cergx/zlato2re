# Iteration1662 — RE-C152 r2 (обычный терминал: авторский текст, коммит записи, транзакционная публикация)

Обзор r1 был прав: конвейер `--script` не был «обычным потребителем». Теперь есть **`replay.placed_terminal`**
(stdin/stdout, как у `kotar_terminal`/`zemfira_terminal`), а CLI с фикстурой **удалены**, а не оставлены
второй машиной состояний.

## Что показывает терминал

```
Admission: PORT_ONLY calculated placed dialogue; …
argv=[…] pid=16992 level=l93_4 target=[103, 122] seed=12345
Page 10082 (L93_2.P292_Chernobogs_Guardian2)
Меня ждет суд... Меня ждет суд...
1. Какой суд?
2. *уйти*
Replies: 10086, 568
```

## Коммит записи — один раз и в живой сессии

`568` → `Closed the conversation; committed soul_povtor=2.` и `session.committed == {'soul_povtor': 2.0}`;
`inspect` печатает `"committed_overrides": {"soul_povtor": 2.0}` — то же живое состояние.

**Важная поправка к r1.** Повторный вход теперь вычисляется из пакета **только с committed override**
(без реtained LastPhrase/LastAnswer) и даёт страницу **10090** (`*молча смотрит на вас*`), а не «снова
закрытие». Прежний вывод «повторный вход повторяет закрытие» был артефактом того, что CLI передавал
re-entry как overrides.

## Транзакционная публикация и точный повтор

- `_publish` двигает `delivery`/`published` только **после** успешного `present_placed_dialogue`;
  любое исключение становится `publication failed: <exc>`.
- Проба `runs/iteration1662-c152/publication_fault.py` роняет публикацию **ответа** один раз:
  `Refused: publication failed: injected publication-edge failure`, `committed` не изменился, страница
  не сдвинулась; затем **та же команда** `10086` проходит (3 вызова публикации, страница 10133,
  `soul_povtor=2` закоммичен).

## Отказы и выход

`abc`, `999`, `-1` — именованные отказы, снимок (`page`, `committed_overrides`) не меняется. `dismiss`
закрывает страницу, `open` снова даёт 10082, `quit`/EOF выходят с кодом 0.

## Тесты и документация

`tests/test_placed_terminal.py` — 9 (пол 9); `replay/README.md` получил раздел с командой запуска,
измеренными потоками и честными PORT_ONLY-ограничениями. Набор: **843 OK**.