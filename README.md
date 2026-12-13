# iOSP — iOS Open Source Project

Дистрибутив Linux (x86_64 / ARM64), который загружается сразу в графическую
оболочку в стиле iOS 16: экран блокировки, SpringBoard с сеткой иконок и доком,
Control Center, Dynamic Island. Никаких GTK-панелей, Xorg и рабочего стола —
только композитор Wayland и одна Qt/PyQt6-оболочка.

**Текущий статус: этап 2** — работающий прототип SpringBoard (UI + взаимодействие).

## Что уже есть

| Компонент | Состояние |
|---|---|
| База: Debian 12 live + Sway + Qt6/PyQt6 | каркас, конфиги, скрипт ISO |
| Lock Screen: часы, дата, виджеты, свайп вверх | готово |
| Home Screen: squircle-иконки, сетка, страницы, док | готово |
| Control Center: 2×2 тумблера, яркость, громкость, медиа | готово |
| Dynamic Island: idle/expanded, живая волна | готово |
| Статус-бар: часы, Wi-Fi, сеть, батарея | готово |
| 20 иконок приложений (векторные глифы) | готово |
| UI-кит: Switch, Slider, Segmented, Rows, Group, NavBar, Alert | готово |
| «Настройки»: группы, тумблеры, тема, яркость, «Об устройстве» | готово |
| «Калькулятор»: полная логика iOS-раскладки | готово |
| «Файлы»: навигация, размеры, текст и картинки | готово |
| «Safari»: QtWebEngine, иначе Qt Network fallback | готово |
| Сборка ISO: Docker + GitHub Actions | готово |

## Быстрый старт (разработка)

```bash
git clone https://github.com/iosp/iosp.git && cd iosp
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/python src/springboard/main.py --windowed --size 430x932
```

или просто `make dev`.

Управление в windowed-режиме:

- свайп вверх (мышью) на экране блокировки — разблокировка, `Space` — тоже;
- свайп по рабочему столу — смена страницы;
- свайп вниз от правого верхнего края — Control Center;
- клик по Dynamic Island — раскрыть/свернуть;
- `C` — Control Center, `L` — заблокировать, `F` — полный экран, `Esc` — закрыть;
- `Ctrl+Q` — выход.

## Структура репозитория

```
iosp/
├── src/springboard/            # оболочка (Python 3, PyQt6)
│   ├── main.py                 # точка входа
│   └── iosp/
│       ├── apps.py             # реестр приложений (ключ, подпись, градиент, глиф)
│       ├── theme.py            # токены: цвета, шрифты, wallpaper
│       ├── figures.py          # векторные глифы приложений (unit-square)
│       ├── symbols.py          # системные символы (Wi-Fi, луна, фонарик…)
│       ├── icons.py            # squircle + рендер иконок + кэш
│       ├── uikit/              # iOS-кит: Switch, Slider, Segmented, Row, Group, NavBar, Alert
│       ├── builtin/            # приложения: Настройки, Safari, Калькулятор, Файлы
│       ├── apphost.py          # полноэкранный хост: zoom-открытие, свайп вниз-домой
│       ├── homescreen.py       # сетка, страницы, док, обои
│       ├── lockscreen.py       # часы, виджеты, свайп-разблокировка
│       ├── dynamic_island.py   # Dynamic Island
│       ├── controls.py         # PillSlider, TileButton, MusicCard
│       ├── control_center.py   # вытягиваемая панель
│       ├── statusbar.py        # часы/радио/батарея (общие примитивы)
│       └── shell.py            # композиция, жесты, стек слоёв, клавиши
├── config/
│   ├── sway/                   # kiosk-конфиг Sway + launcher iosp-shell
│   ├── systemd/                # unit оболочки, autologin на tty1
│   └── live/                   # пакеты и hook для live-build
├── scripts/
│   ├── build-iso.sh            # сборка ISO (Debian 12, amd64)
│   ├── dev-run.sh              # venv + windowed-запуск
│   └── gen-icons.py            # экспорт assets/icons/*.svg
├── docs/                       # архитектура, roadmap, сборка
├── assets/fonts/               # сюда кладётся лицензированный шрифт (SF Pro/Inter)
└── Makefile
```

## Сборка ISO

```bash
make iso            # Debian/Ubuntu-хост с root: live-build + xorriso
make iso-docker     # любой хост с Docker: Debian 12 внутри контейнера
```

В CI (`.github/workflows/iso.yml`) достаточно поставить тег `v0.3` — ISO
собирается на ubuntu-24.04 и прикрепляется к релизу. Артефакт:
`dist/iosp-amd64-YYYYMMDD.iso` + `.sha256`.

Запуск в QEMU:

```bash
qemu-system-x86_64 -m 4096 -enable-kvm -cpu host \
  -cdrom dist/iosp-amd64-*.iso -vga virtio -device virtio-tablet
```

## Правовые заметки

- **SF Pro Display принадлежит Apple** и не распространяется с проектом.
  Положите лицензионную копию в `assets/fonts/`, иначе оболочка использует
  Inter / Helvetica / DejaVu Sans с теми же метриками на глаз.
- iOS, iPhone, Safari, App Store — товарные знаки Apple Inc. iOSP не связан
  с Apple; иконки нарисованы с нуля, код — MIT (см. LICENSE).
- Название «iOS 16» в документации — обозначение стиля, не бренд проекта.

## Дальше

Этап 4 (`docs/01-roadmap.md`): `iosp-settingsd` / `iosp-powerd` / `iosp-appd`
на D-Bus — реальные Wi-Fi, яркость, звук и батарея вместо демо-значений;
этап 5 — полировка анимаций и локализация; этап 6 — ARM64 (Raspberry Pi).
