# Архитектура iOSP

## 1. Цепочка загрузки

```
UEFI / U-Boot (RPi)
  └─ GRUB (x86_64, live ISO) / boot.scr + extlinux (ARM64)
      └─ Linux 6.x: DRM/KMS + fbdev-emulation, input (libinput), ALSA
          └─ systemd → seatd (seat0)
              └─ Sway (wlroots, Wayland, xwayland=off)
                  └─ iosp-shell  (Qt6/PyQt6, единственный клиент, fullscreen)
                      ├─ org.iosp.Shell      — оболочка, жесты, окна
                      ├─ iosp-settingsd      — настройки (JSON, D-Bus)
                      ├─ iosp-powerd         — батарея, яркость
                      ├─ pipewire/wireplumber— звук
                      └─ приложения (Wayland-клиенты, bwrap-песочница)
```

Никакого Xorg, GDM, GNOME и панелей. Композитор — Sway в kiosk-режиме
(`config/sway/config`), альтернатива — `cage -s` (один клиент, минимум кода,
см. `config/systemd/iosp-shell.service`). Weston не используется: его
desktop-shell рисует лишние панели.

## 2. Слои

| Слой | Что входит | Роль |
|---|---|---|
| L0 база | Debian 12 live / Buildroot, ядро, firmware | драйверы, монтирование, systemd |
| L1 сессия | Sway, seatd, logind, pipewire | композиция, ввод, звук, права |
| L2 сервисы | iosp-settingsd, iosp-powerd, iosp-appd | состояние и IPC |
| L3 оболочка | `src/springboard` | экран блокировки, SpringBoard, CC, Island |
| L4 приложения | Qt-клиенты + манифесты | контент |

Правило зависимостей: L3 знает только о D-Bus и файлах, L4 не знает об L3.
Оболочка не запускает приложения «внутри себя»: каждое приложение — отдельный
Wayland-клиент, оболочка лишь просит композитор его показать.

## 3. Модель приложения

```
/usr/share/iosp/apps/com.iosp.calculator/
├── manifest.json      # id, name, icon, exec, categories, minVersion
├── icon.svg
└── bin/calculator     # исполняемый файл (Qt/WebKit/Python)
```

`manifest.json` читает `iosp-appd` и отдаёт оболочке список иконок через
D-Bus. Запуск: `systemd-run --user --scope -- bwrap … <exec>` → приложение
получает свой слой (`swaymsg` … `for_window`), возврат — по `Esc`/жесту «домой».
На этапе 2 реестр захардкожен в `src/springboard/iosp/apps.py`; ключи уже
совпадают с будущими id, миграция — замена одного модуля.

## 4. Состояние и IPC

- `~/.config/iosp/settings.json` — тема, яркость, громкость, обои, порядок иконок
  (`schema: 2`, атомарная запись через `os.replace`).
- D-Bus (session bus):
  - `org.iosp.Shell` — `OpenApp(id)`, `Lock()`, `ShowControlCenter()`;
  - `org.iosp.Settings` — `Get/Set(key)`, `Changed(key, value)`;
  - `org.iosp.Power` — `BatteryLevel` (property), `SetBrightness(v)`.
- Жесты и фокус живут только в оболочке; приложения не получают глобальные
  горячие клавиши, чтобы не ломать киоск.

## 5. Права и безопасность

- Оболочка работает от пользователя `iosp`, без root и без CAP_*.
- Яркость — через `systemd-logind`/sysfs ACL, звук — через pipewire сессии.
- Приложения запускаются в bubblewrap: `--unshare-all --ro-bind /usr`,
  отдельный `$HOME` в `~/.local/share/iosp/apps/<id>/`.
- Никакой сети по умолчанию: сетевой доступ выдаётся флагом в манифесте.
- Обновления — A/B разделы (этап 8), подпись ed25519, откат при неудачном
  старте (systemd `OnFailure=`).

## 6. Производительность

- Цель: 60 fps на 1080p при software-рендере (RPi 4), 120 fps на x86_64 GPU.
- Вся отрисовка — `QPainter` с кэшем иконок (`icons.icon_pixmap`);
  анимации — `QPropertyAnimation`, без QML-сцены и без композиции слоёв.
- Шрифты и глифы векторные, ассеты генерируются (`scripts/gen-icons.py`).

## 7. ARM64 / Raspberry Pi

- RPi 4: `vc4-kms-v3d`, Mesa v3d, Sway работает из коробки.
- RPi 5: нужен свежий kernel ≥ 6.6 и Mesa ≥ 24; при проблемах — `cage` +
  `LIBGL_ALWAYS_SOFTWARE=1` (оболочка на 1080p тянет software-рендер).
- Сборка: Buildroot-конфиг в `config/buildroot/` (этап 6), образ
  `sdcard.img`, U-Boot + extlinux, тот же `/opt/iosp`.

## 8. Ограничения этапа 2

Заглушки: погода и календарь на локскрине (данные не подключены), громкость
не применяется к pipewire, приложения открывают демонстрационную панель.
Всё это закрывается на этапах 3–7, архитектура под них уже размечена.
