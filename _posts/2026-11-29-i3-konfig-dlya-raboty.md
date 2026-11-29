---
layout: post
title: "i3: конфиг для продуктивной работы"
description: "Как настроить i3 на Arch Linux: клавиша-модификатор, рабочие столы, перемещение окон, отступы, строка состояния, автозапуск и проверка конфига"
date: 2026-11-29 21:39:00 +0300
permalink: /i3-konfig-dlya-raboty
categories:
  - linux
  - arch linux
  - tiling
tags:
  - arch-linux
  - i3
  - x11
  - window-manager
  - config
---
<p>i3 не предлагает готовых панелей и меню за исключением минимального набора, зато позволяет собрать рабочий стол под свои задачи. Ниже приведён конфиг, с которого удобно начать, и объяснено, как изменить его без потери рабочего состояния.</p>

<h2>Установка</h2>

<pre><code># Оконный менеджер и базовые утилиты
sudo pacman -S i3 i3status dmenu xterm

# Проверить версию
i3 --version

# Каталог конфигурации
mkdir -p ~/.config/i3
cp /etc/i3/config ~/.config/i3/config 2&gt;/dev/null || true</code></pre>

<p>Если системного файла конфига нет, создайте файл вручную. i3 работает на X11, поэтому перед запуском проверьте тип сеанса. В Wayland вместо него понадобится другой композитор.</p>

<h2>Клавиша-модификатор и запуск программ</h2>

<pre><code># ~/.config/i3/config
set $mod Mod4

bindsym $mod+Return exec i3-sensible-terminal
bindsym $mod+d exec dmenu_run
bindsym $mod+Shift+q kill
bindsym $mod+Shift+c reload
bindsym $mod+Shift+r restart</code></pre>

<p>Переменная <code>$mod</code> задаёт клавишу-модификатор. Значение <code>Mod4</code> обычно означает клавишу с логотипом. Если она занята оболочкой или неудобна, замените её на <code>Mod1</code>, что соответствует <code>Alt</code>.</p>

<p>Команда <code>reload</code> перечитывает конфиг без выхода из сеанса, а <code>restart</code> перезапускает i3. После правки сначала выполните проверку синтаксиса, затем перезагрузите конфиг.</p>

<h2>Навигация и окна</h2>

<pre><code># Фокус
bindsym $mod+j focus left
bindsym $mod+k focus down
bindsym $mod+l focus up
bindsym $mod+semicolon focus right

# Перемещение окна
bindsym $mod+Shift+j move left
bindsym $mod+Shift+k move down
bindsym $mod+Shift+l move up
bindsym $mod+Shift+semicolon move right

# Размер и режим окна
bindsym $mod+f fullscreen toggle
bindsym $mod+Shift+space floating toggle
bindsym $mod+space focus mode_toggle</code></pre>

<p>Схема с <code>hjkl</code> удобна, если вы привыкли к редактору <code>vim</code>. Здесь использованы <code>j k l ;</code>, чтобы клавиша <code>h</code> осталась свободной для других действий. Выберите любой набор, главное, чтобы перемещение окон и фокус не конфликтовали с клавишами приложений.</p>

<h2>Рабочие столы</h2>

<pre><code>set $ws1 "1"
set $ws2 "2"
set $ws3 "3"
set $ws4 "4"

bindsym $mod+1 workspace $ws1
bindsym $mod+2 workspace $ws2
bindsym $mod+3 workspace $ws3
bindsym $mod+4 workspace $ws4

bindsym $mod+Shift+1 move container to workspace $ws1
bindsym $mod+Shift+2 move container to workspace $ws2
bindsym $mod+Shift+3 move container to workspace $ws3
bindsym $mod+Shift+4 move container to workspace $ws4</code></pre>

<p>Четырёх столов обычно достаточно, чтобы разделить браузер, терминалы, почту и музыку. Добавляйте новые по мере необходимости: слишком много пустых столов усложняют навигацию.</p>

<pre><code># Переключение по направлению
bindsym $mod+Shift+Left workspace prev
bindsym $mod+Shift+Right workspace next

# Показать все рабочие столы
bindsym $mod+Tab workspace_back_and_forth</code></pre>

<p>Комбинация <code>workspace_back_and_forth</code> возвращает на предыдущий стол. Это удобнее, чем искать нужный номер, когда вы переключаетесь между двумя задачами.</p>

<h2>Отступы и границы</h2>

<pre><code># Внутренние и внешние отступы
gaps inner 10
gaps outer 4

smart_borders on
new_window pixel 1
hide_edge_borders smart</code></pre>

<p>Отступы делают тайлинг визуально спокойнее. Значение <code>inner</code> задаёт зазор между окнами, <code>outer</code> между окнами и краем экрана. Команда <code>smart_borders on</code> убирает лишние рамки у одиночного окна.</p>

<h2>Строка состояния</h2>

<pre><code>bar {
    status_command i3status
    position bottom
    font pango:DejaVu Sans Mono 10
    colors {
        background #2e3440
        statusline #d8dee9
        focused_workspace #88c0d0 #2e3440 #d8dee9
    }
}</code></pre>

<p>Строка состояния запускается как часть конфига. Если панель не появилась, проверьте, установлен ли пакет <code>i3status</code>, и выполните его вручную. Для замены панели позже можно использовать другой статусный модуль, но сначала добейтесь стабильной работы базового варианта.</p>

<h2>Правила для окон</h2>

<pre><code># Плавающие окна для служебных приложений
for_window [class="pavucontrol"] floating enable
for_window [class="Gimp"] floating enable

# Отправить мессенджер на отдельный стол
assign [class="Telegram"] $ws4

# Запрет на тайлинг для диалогов
for_window [window_type="dialog"] floating enable</code></pre>

<p>Правила задаются по классу, заголовку или типу окна. Узнать класс можно командой <code>xprop</code> с указателем мыши. Не добавляйте много правил сразу: если окно ведёт себя не так, проверьте каждое по отдельности.</p>

<h2>Автозапуск</h2>

<pre><code>exec --no-startup-id nm-applet
exec --no-startup-id picom
exec --no-startup-id feh --bg-fill ~/wallpapers/01.jpg
exec --no-startup-id volumeicon</code></pre>

<p>Команды с <code>exec</code> запускаются один раз при старте i3, а <code>exec_always</code> и при перезапуске. Флаг <code>--no-startup-id</code> убирает лишние уведомления от X11. Если программа не стартует, проверьте её имя и запустите команду вручную в терминале.</p>

<h2>Проверка конфига</h2>

<pre><code># Проверка синтаксиса
i3 -C -c ~/.config/i3/config

# Перезагрузка без выхода
# $mod+Shift+c

# Если конфиг сломан, восстановить из копии
cp ~/.config/i3/config.bak ~/.config/i3/config</code></pre>

<p>Проверка синтаксиса показывает ошибку до перезагрузки оболочки. Перед серьёзными изменениями сохраните копию конфига: при ошибке i3 может запуститься с настройками по умолчанию, и привычные клавиши перестанут работать.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Клавиша <code>Mod4</code> не работает, проверьте раскладку и конфликт с оболочкой</li>
 <li><code>dmenu</code> не открывается, установите пакет <code>dmenu</code></li>
 <li>Панель пустая, проверьте <code>i3status</code> и команду <code>status_command</code></li>
 <li>Окно не плавает, сверьте класс через <code>xprop</code></li>
 <li>Конфиг не применяется, выполните <code>reload</code> и проверьте путь к файлу</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://i3wm.org/docs/userguide.html">Документация i3: пользовательское руководство</a>, команды и примеры</li>
 <li><a href="https://wiki.archlinux.org/title/I3">ArchWiki: i3</a>, установка и настройка</li>
</ul>

<h2>Заключение</h2>

<p>Хороший конфиг i3 начинается с малого: клавиша-модификатор, запуск терминала, несколько рабочих столов и отступы. Проверяйте синтаксис перед перезагрузкой и добавляйте правила по одному. Так рабочий стол останется предсказуемым даже после долгой настройки.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/goryachie-klavishi-kde-gnome">Статья о горячих клавишах в KDE и GNOME</a></small></p>
