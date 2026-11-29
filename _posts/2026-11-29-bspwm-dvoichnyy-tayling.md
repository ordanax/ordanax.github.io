---
layout: post
title: "bspwm: двоичный тайлинг и команды bspc"
description: "Как настроить bspwm на Arch Linux: дерево окон, команды bspc, сочетания клавиш, правила для приложений, sxhkd и строка состояния"
date: 2026-11-29 00:00:00 +0300
permalink: /bspwm-dvoichnyy-tayling
categories:
  - linux
  - arch linux
  - tiling
tags:
  - arch-linux
  - bspwm
  - x11
  - sxhkd
  - window-manager
---
<p>bspwm раскладывает окна в виде двоичного дерева. В отличие от i3, здесь нет готовых раскладок: положение окна определяется деревом и командами <code>bspc</code>. Такой подход требует привычки, но даёт точный контроль над каждым разделом экрана.</p>

<h2>Установка</h2>

<pre><code>sudo pacman -S bspwm sxhkd xterm polybar

# Примеры конфигов из пакета
mkdir -p ~/.config/bspwm ~/.config/sxhkd
cp /usr/share/doc/bspwm/examples/bspwmrc ~/.config/bspwm/bspwmrc
cp /usr/share/doc/bspwm/examples/sxhkdrc ~/.config/sxhkd/sxhkdrc
chmod +x ~/.config/bspwm/bspwmrc

# Запуск
startx /usr/bin/bspwm-session</code></pre>

<p>Если каталог с примерами отсутствует, создайте файлы вручную. Конфиг <code>bspwmrc</code> должен быть исполняемым: он выполняется как сценарий при старте менеджера.</p>

<h2>Как устроено дерево</h2>

<pre><code># Просмотреть дерево окон
bspc tree all

# Текущий рабочий стол
bspc desktop -f focused

# Список мониторов
bspc query -M --names

# Список окон
bspc query -N --names</code></pre>

<p>Каждый монитор содержит рабочие столы, а стол содержит узлы с окнами. Команда <code>bspc tree all</code> показывает эту структуру текстом. Понимание дерева помогает понять, почему окно оказалось узким или почему новый раздел появился не там, где ожидалось.</p>

<h2>Сочетания клавиш через <code>sxhkd</code></h2>

<pre><code># ~/.config/sxhkd/sxhkdrc
super + Return
    xterm

super + d
    dmenu_run

super + {j,k}
    bspc node -f {west,south}

super + shift + {j,k}
    bspc node -m {west,south}

super + {1,2,3,4}
    bspc desktop -f ^{1,2,3,4}</code></pre>

<p>Файл <code>sxhkdrc</code> состоит из пар: строка с клавишами и строка с командой. Отступ перед командой обязателен. Фигурные скобки задают несколько вариантов, поэтому небольшой файл заменяет десятки отдельных правил.</p>

<pre><code># Перезапустить sxhkd после правки
pkill -USR1 -x sxhkd

# Проверить процесс
pgrep -a sxhkd</code></pre>

<p>Сигнал <code>USR1</code> заставляет <code>sxhkd</code> перечитать конфиг без выхода из сеанса. Если клавиша не работает, запустите <code>sxhkd</code> в терминале: он покажет ошибку в строке правил.</p>

<h2>Основной конфиг bspwm</h2>

<pre><code>#!/bin/bash
bspc monitor -d 1 2 3 4 5

bspc config border_width 2
bspc config window_gap 10
bspc config split_ratio 0.55

bspc config focus_follows_pointer true
bspc config pointer_modifier mod4
bspc config pointer_action1 move
bspc config pointer_action3 resize_corner

bspc config remove_disabled_monitors true
bspc config remove_unplugged_monitors true</code></pre>

<p>Параметр <code>split_ratio</code> задаёт пропорцию нового раздела. Значение <code>0.5</code> делит экран пополам, а <code>0.55</code> делает чуть больше первое окно. Отступы и ширина рамки задаются здесь же, без отдельного инструмента.</p>

<p>Строки <code>remove_disabled_monitors</code> и <code>remove_unplugged_monitors</code> полезны на ноутбуке: после отключения внешнего экрана дерево не сохраняет пустые разделы.</p>

<h2>Поведение новых окон</h2>

<pre><code># Открывать новые окна справа или снизу
bspc config initial_polarity second_child

# Вставить окно как брат активного узла
bspc config insertion_mode auto

# Пример правила в bspwmrc
bspc rule -a Gimp state=floating
bspc rule -a pavucontrol state=floating center=true
bspc rule -a Telegram desktop=^4</code></pre>

<p>Правила задаются по классу окна, которое можно узнать через <code>xprop</code>. Состояние <code>floating</code> подходит для служебных окон и диалогов. Не добавляйте много правил сразу: проверяйте каждое на отдельном приложении.</p>

<h2>Работа с деревом вручную</h2>

<pre><code># Повернуть разделение узла
bspc node -R 90

# Сделать окно плавающим
bspc node -t floating

# Закрыть узел
bspc node -c

# Переместить узел на другой стол
bspc node -m ^3</code></pre>

<p>Команда <code>-R 90</code> меняет направление разделения, если оно не устраивает. В bspwm это обычный приём: сначала создаётся узел, затем его поворачивают. После нескольких дней работы такие команды становится легче предвидеть.</p>

<h2>Строка состояния</h2>

<pre><code># ~/.config/bspwm/bspwmrc
polybar --reload main &amp;

# ~/.config/i3status/config не используется,
# данные берутся из модулей polybar

# Проверить запуск
pgrep -a polybar</code></pre>

<p><code>bspwm</code> не содержит встроенной панели. Обычно ставят <code>polybar</code> или <code>lemonbar</code>. В конфиге bspwm достаточно одной строки запуска, а модули настраиваются отдельно.</p>

<h2>Автозапуск</h2>

<pre><code>~/.config/bspwm/bspwmrc:

picom &amp;
feh --bg-fill ~/wallpapers/01.jpg &amp;
nm-applet &amp;
~/.config/polybar/launch.sh &amp;</code></pre>

<p>Все фоновые программы запускаются из <code>bspwmrc</code> до появления окон. Если панель перекрывает окна, проверьте параметр <code>bottom</code> в её конфиге и порядок запуска.</p>

<h2>Переход с i3</h2>

<ul>
 <li>В i3 раскладка задаётся командой, в bspwm получается из дерева</li>
 <li>Клавиши хранятся в <code>sxhkdrc</code>, а не в конфиге менеджера</li>
 <li>Конфиг <code>bspwmrc</code> нужно сделать исполняемым сценарием</li>
 <li>Для панели используется отдельная программа</li>
 <li>Правила задаются командой <code>bspc rule</code></li>
</ul>

<p>Не пытайтесь перенести конфиг i3 напрямую. Начните с примеров из пакета, назначьте клавиши запуска терминала и переключения столов, затем добавьте правила и панель.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Клавиши не работают, проверьте <code>sxhkd</code> и команду перезагрузки</li>
 <li>Окна открываются в одном углу, проверьте <code>split_ratio</code> и <code>initial_polarity</code></li>
 <li>Панель не запускается, добавьте её в <code>bspwmrc</code> с символом <code>&amp;</code></li>
 <li>Правило не применяется, сверьте класс окна через <code>xprop</code></li>
 <li>После смены мониторов появились пустые столы, включите удаление отключённых мониторов</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://github.com/baskerville/bspwm">Документация bspwm</a>, команды и примеры</li>
 <li><a href="https://wiki.archlinux.org/title/Bspwm">ArchWiki: bspwm</a>, установка и настройка</li>
</ul>

<h2>Заключение</h2>

<p>bspwm подходит тем, кто хочет управлять каждым окном через дерево, а не через готовые раскладки. Установите пакеты, скопируйте примеры конфигов и освойте несколько команд <code>bspc</code>. Когда станут понятны поворот узла и правила для приложений, рабочий стол будет собираться быстро и без лишних служб.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/openbox-legkiy-i-nastraivaemyy">Статья про Openbox</a></small></p>
