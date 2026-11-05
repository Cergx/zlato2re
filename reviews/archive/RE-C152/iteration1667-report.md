# Iteration1667 — RE-C152 r3 (inspect показывает общую доставку)

Снятие доставки, которого требовал обзор r3, теперь видно в собственных данных потребителя:

```
inspect                    -> {"generation": 1, "active": true}
568          (закрытие)    -> {"generation": 2, "active": false}
open                       -> {"generation": 3, "active": true}
dismiss                    -> {"generation": 4, "active": false}
```

Каждый принятый переход сдвигает поколение ровно один раз: закрытие и `dismiss` завершают доставку,
открытая страница её реактивирует.

Тест `test_inspect_exposes_the_shared_delivery_retirement` (пол 14). `replay/README.md` описывает поля
доставки и отказ при отсутствующем источнике диалога.

Набор: **848 OK** (было 847).