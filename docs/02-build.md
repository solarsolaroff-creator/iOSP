# Сборка и запуск

## 0. Требования для разработки

- Python 3.11+ и PyQt6 (`pip install -r requirements.txt`).
- Wayland для kiosk-запуска; для разработки хватает X11/окна.
- Для ISO: Debian 12 (или Ubuntu 24.04) x86_64, root:

```bash
apt install live-build xorriso isolinux squashfs-tools qemu-system-x86
```

## 1. Windowed-разработка

```bash
make dev                          # 430x932
IOSP_SIZE=1280x800 make dev       # планшет/десктоп
make check                        # байт-компиляция модулей
make icons                        # assets/icons/*.svg
```

Быстрые клавиши: `Space` — разблокировать, `L` — заблокировать, `C` — Control
Center, `F` — полный экран, `Esc` — закрыть окно/панель, `Ctrl+Q` — выход.

## 2. Сборка ISO (x86_64)

```bash
sudo ./scripts/build-iso.sh amd64
# результат: dist/iosp-amd64-YYYYMMDD.iso (+ .sha256)
```

Скрипт один раз делает `lb config`, затем каждый запуск пересобирает:
- `src/springboard` → `/opt/iosp/springboard`;
- `config/sway/iosp-session` → `/opt/iosp/bin/iosp-shell`;
- `config/sway/config` → `/etc/iosp/sway.conf`;
- unit-файл + autologin → systemd;
- `config/live/packages.list.chroot` → список пакетов;
- hook → пользователь `iosp`, `graphical.target`, `iosp-shell.service`.

Проверка в QEMU:

```bash
qemu-system-x86_64 -m 4096 -enable-kvm -cpu host \
  -cdrom dist/iosp-amd64-*.iso -vga virtio -device virtio-tablet
```

Запись на флешку:

```bash
sudo dd if=dist/iosp-amd64-*.iso of=/dev/sdX bs=4M status=progress oflag=sync
```

## 3. Сессия на железе

Ядро грузится → systemd → `iosp-shell.service` → `cage -s -- iosp-shell`.
Внутри `iosp-shell` выставляет `QT_QPA_PLATFORM=wayland` и запускает
`main.py --hide-cursor`.

Если нужен Sway вместо cage (например, для отладочных окон):

```bash
# /etc/systemd/system/iosp-shell.service
ExecStart=/usr/bin/dbus-run-session -- /usr/bin/sway --config /etc/iosp/sway.conf
```

`Ctrl+Alt+F2` — консоль восстановления (getty на tty2).

## 4. ARM64 / Raspberry Pi

Этап 6 добавит `config/buildroot/`. Пока вручную:

```bash
# на RPi OS (64-bit) достаточно пакетов
sudo apt install python3-pyqt6 qt6-wayland cage seatd fonts-inter
sudo cp -a src/springboard /opt/iosp/springboard
sudo install -m755 config/sway/iosp-session /opt/iosp/bin/iosp-shell
```

- RPi 4: `dtoverlay=vc4-kms-v3d`, Mesa v3d — Sway/cage работают.
- RPi 5: ядро ≥ 6.6, Mesa ≥ 24. Если экран чёрный — проверьте
  `LIBGL_ALWAYS_SOFTWARE=1` и `QT_QPA_PLATFORM=wayland`.
- Сенсор: `libinput` видит панель как touchscreen; жесты уже реализованы
  через `mousePress/Move/Release`, отдельный драйвер не нужен.

## 5. Частые проблемы

| Симптом | Причина / решение |
|---|---|
| `could not connect to display` | нет `XDG_RUNTIME_DIR`/Wayland; запустите с `--windowed` |
| `qt.qpa.plugin: could not find the Qt platform plugin "wayland"` | `apt install qt6-wayland` |
| чёрный экран в QEMU с virtio-gpu | добавьте `-vga std` или `LIBGL_ALWAYS_SOFTWARE=1` |
| `Permission denied /dev/dri` | пользователь не в группе `video,render` |
| нет звука | `systemctl --user enable --now pipewire wireplumber` |
| шрифт «не как в iOS» | положите лицензированный SF Pro в `assets/fonts/` |
| ISO не грузится в UEFI | `lb config --bootloader efi,syslinux` и пересборка |

## 6. Публикация на GitHub

```bash
git init && git add . && git commit -m "iOSP: stage 1-2 (base + SpringBoard)"
git branch -M main
git remote add origin git@github.com:<you>/iosp.git
git push -u origin main
```

Лицензия — MIT (`LICENSE`). Шрифты и товарные знаки Apple в репозиторий не
попадают: иконки нарисованы кодом, шрифт подключается локально.

## 7. Сборка без Debian-хоста (Docker и CI)

`live-build` требует Debian/Ubuntu, root и настоящий chroot. Если такого хоста
нет, есть два пути, оба дают тот же ISO:

```bash
make iso-docker          # Docker + Debian 12, ничего ставить не нужно
```

```bash
# GitHub Actions: .github/workflows/iso.yml
git tag v0.3 && git push origin v0.3
# → job "iso" собирает dist/iosp-amd64-*.iso и прикрепляет к релизу
```

Внутри: `docker build -t iosp-iso build/` → `debian:bookworm` + `live-build`,
затем `scripts/build-iso.sh amd64` с `--privileged` (нужен chroot/mount).

## 8. Ограничения окружения MargyCode

Оболочка iOSP разрабатывается на телефоне в Alpine 3.22 (proot, musl), а не в
Debian. Отсюда:

- `lb`, `apt`, `debootstrap` здесь отсутствуют, chroot/loop-mount недоступны —
  **Debian-ISO локально в этом окружении не собирается**;
- PyQt6 для musl не поставляется колесом, поэтому GUI не запускается в самом
  приложении; код проверяется `compileall` + `pyflakes`, а запуск — на
  Debian/Ubuntu или в контейнере;
- рабочая схема: правки на телефоне → `git push` → CI собирает ISO.

Проверка образа после сборки:

```bash
qemu-system-x86_64 -m 4096 -enable-kvm -cpu host -cdrom dist/iosp-amd64-*.iso \
  -vga virtio -device virtio-tablet -display gtk
```

Внутри QEMU: загрузка → Sway → SpringBoard (локскрин, свайп вверх, домашний
экран, Control Center, Dynamic Island, четыре приложения).
