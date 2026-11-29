---
layout: post
title: "Sway: i3 на Wayland, первый конфиг и работа"
description: "Как настроить Sway на Arch Linux: мониторы, модификатор, рабочие столы, автозапуск и отличия от i3, если вы пришли с X11"
date: 2026-11-29 00:00:00 +0300
permalink: /sway-i3-na-wayland
categories:
  - linux
  - arch linux
  - wayland
tags:
  - arch-linux
  - sway
  - wayland
  - i3
  - config
---
<p>Sway это тайловый композитор для Wayland, который использует конфигурацию в стиле i3. Если вы привыкли к i3 на X11,большая часть навыков переносится без изменений. Разберём установку и минимальный конфиг, с которым можно работать с первого запуска.</p>

<h2>Установка</h2>

<pre><code>sudo pacman -S sway swayidle swaylock waybar wofi alacritty

# Дополнительно для обмена буфера
sudo pacman -S wl-clipboard

# Проверить версию
sway --version</code></pre>

<p>Пакет <code>sway</code> включает композитор и утилиту <code>swaymsg</code> для управления из скриптов. Для входа через менеджер дисплея установите пакет с сеансом <code>sway-desktop</code>, если он есть в вашем репозитории.</p>

<h2>Первый конфиг</h2>

<p>Создайте файл <code>~/.config/sway/config</code>:</p>

<pre><code># Мониторы
output * bg ~/wallpaper.jpg fill
output DP-1 resolution 2560x1440@120 position 0,0 scale 1

# Модификатор
set $mod Mod4

# Терминал и запуск приложений
bindsym $mod+Return exec alacritty
bindsym $mod+d exec wofi --show drun

# Закрытие окна и выход
bindsym $mod+Shift+q kill
bindsym $mod+Shift+e exec swaynag -t warning -m 'Выход?' -B 'Да' 'sway exit'

# Перемещение фокуса
bindsym $mod+Left focus left
bindsym $mod+Right focus right
bindsym $mod+Up focus up
bindsym $mod+Down focus down

# Рабочие столы
bindsym $mod+1 workspace 1
bindsym $mod+2 workspace 2
bindsym $mod+Shift+1 move container to workspace 1

# Панель
bar {
    position top
    status_command waybar
}</code></pre>

<p>Проверить синтаксис можно через <code>sway -t</code>, а применить правки без перезапуска, нажав модификатор, Shift и C. Если конфиг содержит ошибку, композитор покажет её в логе.</p>

<h2>Отличия от i3</h2>

<ul>
 <li>Вместо <code>xrandr</code> используется секция <code>output</code> в конфиге</li>
 <li>Команды <code>xdotool</code> и <code>wmctrl</code> не работают, используйте swaymsg</li>
 <li>Скриншоты делаются через grim и slurp, а не через scrot</li>
 <li>Буфер обмена Wayland отделён от X11, для старых приложений ставьте xclip</li>
 <li>Переменные окружения задаются через <code>exec env</code> или файл сеанса</li>
</ul>

<pre><code># Аналог i3-команд через swaymsg
swaymsg -t get_outputs
swaymsg -t get_tree

# Управление окнами из скрипта
swaymsg workspace 2
swaymsg move container to workspace 3</code></pre>

<p>Ключ <code>-t</code> выдаёт структурированный вывод в формате JSON. Это удобно для скриптов и статусных панелей.</p>

<h2>Автозапуск и блокировка</h2>

<pre><code># ~/.config/sway/config
exec swayidle -w \
    timeout 300 'swaylock -f' \
    timeout 600 'swaymsg "output * dpms off"' \
    resume 'swaymsg "output * dpms on"'

exec wl-copy &lt; /dev/null
exec /usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1</code></pre>

<p>Команда <code>swayidle</code> блокирует экран через пять минут и выключает мониторы через десять. Проверить процесс можно через <code>pgrep -a swayidle</code>.</p>

<h2>Проверка конфига</h2>

<pre><code># Проверка синтаксиса
sway -t

# Список выходов
swaymsg -t get_outputs | head -40

# Лог запуска
journalctl --user -u sway --no-pager | tail -50</code></pre>

<p>Если окна не появляются, проверьте, запущен ли сеанс Wayland и нет ли ошибок в конфиге. Команда <code>echo $XDG_SESSION_TYPE</code> должна вывести <code>wayland</code>.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Монитор не включается, укажите разрешение и частоту в секции output</li>
 <li>Привязка не срабатывает, проверьте модификатор и раскладку клавиатуры</li>
 <li>Буфер обмена пуст, установите wl-clipboard и проверьте wl-paste</li>
 <li>Скриншот не работает, используйте grim вместо утилит X11</li>
 <li>Нет агента аутентификации, добавьте polkit-агент в автозапуск</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Sway">ArchWiki: Sway</a>, установка и настройка</li>
 <li><a href="https://swaywm.org/docs/">Документация Sway</a>, команды и конфигурация</li>
</ul>

<h2>Заключение</h2>

<p>Sway позволяет перенести привычки из i3 почти без переучивания: тот же модификатор, рабочие столы и управление окнами. Главное отличие, все утилиты X11 заменяются на Wayland-аналоги, а мониторы настраиваются внутри конфига. Начните с минимального файла и проверяйте его через <code>sway -t</code> перед каждым перезапуском.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/perehod-na-wayland-cheklist">Статья о переходе на Wayland</a></small></p>
