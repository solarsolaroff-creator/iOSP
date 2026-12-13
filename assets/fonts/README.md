# Шрифты

Оболочка ищет шрифт в таком порядке:

1. `SF Pro Display` / `SF Pro Text`
2. `Inter Display` / `Inter`
3. `Helvetica Neue`, `DejaVu Sans`

**SF Pro принадлежит Apple и не распространяется с iOSP.** Положите сюда
лицензионную копию (`SF-Pro-Display-*.otf`), если она у вас есть — файлы
попадут в `.gitignore` и не уйдут в публичный репозиторий.

Легальная альтернатива с почти теми же метриками — **Inter** (SIL OFL 1.1):
https://rsms.me/inter/ . На Debian ставится пакетом `fonts-inter`, и оболочка
подхватит его автоматически.

Дополнительно: `assets/fonts/` сканируется при старте (`theme.load_fonts()`),
поддерживаются `.ttf` и `.otf`.
