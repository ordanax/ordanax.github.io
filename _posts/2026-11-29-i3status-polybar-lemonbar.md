---
layout: post
title: "i3status, polybar или lemonbar: как выбрать строку состояния"
description: "Сравнение трёх способов сделать панель в i3: простой i3status, стилизуемый polybar и минимальный lemonbar со своим сценарием, примеры конфигов и типичные ошибки"
date: 2026-11-29 00:00:00 +0300
permalink: /i3status-polybar-lemonbar
categories:
  - linux
  - arch linux
  - tiling
tags:
  - arch-linux
  - i3
  - polybar
  - lemonbar
  - statusbar
---
<p>В i3 строка состояния отделена от оконного менеджера: можно оставить обычный <code>i3status</code>, поставить polybar или собрать панель на lemonbar. Выбор зависит от того, нужны ли стили, клики по модулям и собственные сценарии. Ниже сравнение и рабочие примеры.</p>

<h2><code>i3status</code>: минимальный вариант</h2>

<pre><code>sudo pacman -S i3status

# ~/.config/i3/config
bar {
    status_command i3status
    position bottom
}

# ~/.config/i3status/config
general {
    colors = true
    interval = 5
}

order += "cpu_usage"
order += "memory"
order += "disk /"
order += "wireless _first_"
order += "volume master"
order += "battery 0"
order += "tztime local"

tztime local {
    format = "%H:%M %d.%m"
}</code></pre>

<p>i3status почти не требует настроек и хорошо подходит для первого рабочего стола. Он показывает время, сеть, нагрузку и заряд батареи, но не умеет рисовать сложные виджеты. Щелчки по модулям в стандартном режиме не работают.</p>

<p>Проверить вывод можно в терминале командой <code>i3status</code>. Если строка в панели пустая, причина почти всегда в отсутствии пакета или в ошибке конфига.</p>

<h2><code>polybar</code>: гибкая панель</h2>

<pre><code>sudo pacman -S polybar

# ~/.config/polybar/config.ini
[bar/default]
monitor = eDP-1
bottom = true
height = 32
background = #2e3440
foreground = #d8dee9
modules-left = i3
modules-center = date
modules-right = cpu memory volume

[module/date]
type = internal/date
interval = 1
date = %H:%M

[module/i3]
type = internal/i3
pin-workspaces = true</code></pre>

<pre><code># ~/.config/i3/config
exec --no-startup-id polybar --reload default

# Перезапустить панель
pkill polybar &amp;&amp; polybar --reload default &amp;</code></pre>

<p>polybar поддерживает иконки, цвета, клики по модулям и несколько мониторов. Для i3 есть встроенный модуль <code>internal/i3</code>, который показывает рабочие столы и реагирует на нажатия. Имя монитора берётся из <code>xrandr --query</code>.</p>

<p>Конфиг разделён на секции: сначала описывается панель, затем модули. Если модуль не появился, запустите polybar в терминале: сообщение об ошибке укажет на неверное имя секции или отсутствующий шрифт.</p>

<h2><code>lemonbar</code>: панель как сценарий</h2>

<pre><code># Пакет из AUR, например
paru -S lemonbar-xft-git

# ~/.config/i3/bar.sh
#!/bin/bash
while true; do
    CPU=$(grep -m1 'cpu ' /proc/stat | awk '{printf "%.0f", 100-($5*100)/($2+$3+$4+$5)}')
    TIME=$(date '+%H:%M')
    echo "%{l} CPU: ${CPU}%  %{c}${TIME}"
    sleep 2
done | lemonbar -p -g 1920x30+0+0 -f "DejaVu Sans:size=10"</code></pre>

<pre><code># ~/.config/i3/config
exec --no-startup-id ~/.config/i3/bar.sh</code></pre>

<p>lemonbar не знает про i3, сеть и батарею: он только выводит то, что ему передал сценарий. Это даёт полный контроль над форматом, но требует писать и поддерживать код. Для простой строки с временем и нагрузкой этого достаточно.</p>

<p>Формат <code>%{l}</code> и <code>%{c}</code> задаёт выравнивание. Если шрифт с иконками отсутствует, панель покажет квадраты, поэтому сначала используйте обычный шрифт.</p>

<h2>Сравнение</h2>

<ul>
 <li><code>i3status</code>: быстрая настройка, мало зависимостей, нет стилей и кликов</li>
 <li><code>polybar</code>: много готовых модулей, стили и клики, конфиг крупнее</li>
 <li><code>lemonbar</code>: минимальный инструмент, всё остальное пишется в сценарии</li>
 <li><code>i3status</code> подходит для ноутбука и первой настройки</li>
 <li><code>polybar</code> удобен на рабочем столе с несколькими мониторами</li>
 <li><code>lemonbar</code> выбирают, когда нужен нестандартный формат вывода</li>
</ul>

<p>Начните с i3status. Если захочется цветов, кликов и аккуратных модулей, переходите на polybar. lemonbar имеет смысл только тогда, когда готовые модули не подходят.</p>

<h2>Модули и команды</h2>

<pre><code># polybar: проверить доступные модули
polybar --list-modules

# i3status: проверить вывод
i3status | head -20

# lemonbar: проверить имя шрифта
fc-match "DejaVu Sans"</code></pre>

<p>Команда <code>polybar --list-modules</code> показывает, какие модули доступны в установленной версии. Для i3status удобно смотреть вывод напрямую, а для lemonbar проверять шрифт через <code>fc-match</code>.</p>

<h2>Несколько мониторов</h2>

<pre><code># polybar: отдельная панель на каждый выход
[bar/main]
monitor = eDP-1

[bar/second]
monitor = HDMI-A-1
modules-right = date</code></pre>

<pre><code>exec --no-startup-id polybar --reload main &amp;
exec --no-startup-id polybar --reload second &amp;</code></pre>

<p>Имена выходов переменны: после смены кабеля панель может не появиться. Проверяйте <code>xrandr --query</code> и указывайте текущее имя монитора в конфиге.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Панель не появляется, проверьте команду <code>status_command</code> в конфиге i3</li>
 <li>polybar падает сразу, проверьте имя монитора и модули</li>
 <li>Иконки отображаются квадратами, установите шрифт с иконками</li>
 <li>lemonbar показывает пустую строку, проверьте сценарий и вывод вручную</li>
 <li>Клики по модулям не работают, проверьте настройки модуля <code>i3</code> в <code>polybar</code></li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://github.com/polybar/polybar/wiki">Документация polybar</a>, модули и параметры</li>
 <li><a href="https://i3wm.org/docs/userguide.html">Документация i3: строка состояния</a>, подключение панели</li>
</ul>

<h2>Заключение</h2>

<p>Для большинства пользователей i3 достаточно <code>i3status</code>: он прост и почти не ломается. Когда нужны стили и клики, ставьте <code>polybar</code>. Сценарий на <code>lemonbar</code> подходит для нестандартных задач, где важна полная свобода формата, а не готовые модули.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/i3-konfig-dlya-raboty">Статья про конфиг i3</a></small></p>
