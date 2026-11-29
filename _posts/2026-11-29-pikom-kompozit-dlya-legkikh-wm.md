---
layout: post
title: "picom: композит для лёгких оконных менеджеров"
description: "Как настроить picom в i3, Openbox и bspwm: установка, конфиг picom.conf, тени, размытие, vsync, производительность и типичные ошибки"
date: 2026-11-29 00:00:00 +0300
permalink: /pikom-kompozit-dlya-legkikh-wm
categories:
  - linux
  - arch linux
  - desktop
tags:
  - arch-linux
  - picom
  - x11
  - compositor
  - performance
---
<p>Оконные менеджеры вроде i3 и Openbox не рисуют тени и размытие сами. За это отвечает композит, а в Arch Linux чаще всего используют <code>picom</code>. Он добавляет эффекты, но может заметно нагружать процессор, поэтому настройку стоит делать постепенно и проверять результат.</p>

<h2>Установка и запуск</h2>

<pre><code>sudo pacman -S picom

# Проверить версию
picom --version

# Запуск с конфигом
picom --config ~/.config/picom/picom.conf

# Проверить процесс
pgrep -a picom</code></pre>

<p>Если конфиг не указан, <code>picom</code> использует встроенные значения. Создайте собственный файл в каталоге <code>~/.config/picom</code>, чтобы настройки сохранялись после обновлений.</p>

<h2>Базовый конфиг</h2>

<pre><code># ~/.config/picom/picom.conf
backend = "glx"
vsync = true

shadow = true
shadow-radius = 12
shadow-offset-x = -8
shadow-offset-y = -8
shadow-opacity = 0.35

fading = true
fade-in-step = 0.03
fade-out-step = 0.03
fade-delta = 5

corner-radius = 6
inactive-opacity = 0.95
active-opacity = 1.0</code></pre>

<p>Параметр <code>backend</code> выбирает способ отрисовки. Значение <code>glx</code> подходит для большинства систем с аппаратным ускорением, <code>xrender</code> медленнее, но работает там, где нет драйвера. Включите <code>vsync</code>, если замечаете разрывы изображения при прокрутке.</p>

<h2>Автозапуск</h2>

<pre><code># i3
exec_always --no-startup-id picom --config ~/.config/picom/picom.conf

# Openbox
# ~/.config/openbox/autostart
picom --config ~/.config/picom/picom.conf &amp;

# bspwm
# ~/.config/bspwm/bspwmrc
picom --config ~/.config/picom/picom.conf &amp;</code></pre>

<p>В <code>i3</code> лучше использовать <code>exec_always</code>, чтобы композит не исчезал после перезапуска менеджера. В Openbox и bspwm команда добавляется в сценарий автозапуска с символом <code>&amp;</code>. Оставьте только один источник запуска, иначе появятся два процесса.</p>

<h2>Размытие фона</h2>

<pre><code>blur {
    enabled = true
    size = 12
    deviation = 8
}

blur-background-exclude = [
    "window_type = 'menu'",
    "window_type = 'tooltip'",
    "class_g = 'polybar'"
];</code></pre>

<p>Размытие выглядит красиво, но сильно нагружает видеокарту. Включите его только на мощном компьютере и исключите панель, меню и подсказки. Если интерфейс начал тормозить, первым делом отключите <code>blur</code> и сравните результат.</p>

<h2>Исключения для окон</h2>

<pre><code>shadow-exclude = [
    "class_g = 'Conky'",
    "class_g = 'polybar'",
    "_NET_WM_WINDOW_TYPE@:a = 'DESKTOP'"
];

fade-exclude = [
    "class_g = 'Firefox'"
];</code></pre>

<p>Исключения нужны, чтобы эффекты не применялись к панелям, рабочему столу и видео. Класс окна можно посмотреть через <code>xprop</code>. Добавляйте исключения по одному и проверяйте, не исчезла ли тень там, где она нужна.</p>

<h2>Производительность</h2>

<pre><code># Проверить загрузку процессора
top -p $(pgrep -x picom | head -1)

# Запустить без эффектов для сравнения
picom --config /dev/null --backend xrender

# Отключить размытие на время
picom --config ~/.config/picom/picom.conf --no-blur</code></pre>

<p>Если ноутбук греется или вентилятор работает постоянно, попробуйте <code>xrender</code>, отключите размытие и уменьшите радиус тени. Флаг <code>--no-blur</code> помогает быстро проверить, не размытие ли вызывает просадки.</p>

<h2>Проверка конфига</h2>

<pre><code># Запуск в терминале покажет ошибки
picom --config ~/.config/picom/picom.conf

# Пример сообщения о неизвестном параметре
# [ error ] config: unknown option

# Перезапустить композит
pkill -x picom &amp;&amp; picom --config ~/.config/picom/picom.conf &amp;</code></pre>

<p>Фоновый запуск скрывает сообщения об ошибках. Если эффекты не появились, остановите picom и запустите его в терминале. Там сразу видно, неверно ли имя параметра или отсутствует файл конфига.</p>

<h2>Совместимость</h2>

<ul>
 <li>В <code>Wayland</code> <code>picom</code> не работает, эффекты задаёт композитор оболочки</li>
 <li>Несколько копий композитора дают дубли теней и лишнюю нагрузку</li>
 <li>Старые версии не понимают секцию <code>blur</code>, проверьте версию пакета</li>
 <li>Панель <code>polybar</code> лучше исключить из теней и размытия</li>
 <li>Видеоплееры иногда мигают при включённом <code>vsync</code></li>
</ul>

<p>Если вы перешли с <code>i3</code> на <code>Openbox</code> и оставили <code>picom</code> в автозапуске обоих менеджеров, проверьте процессы. Достаточно одного работающего композитора.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Теней нет, проверьте shadow и путь к конфигу</li>
 <li>Экран мигает, попробуйте выключить vsync</li>
 <li>Размытие тормозит, отключите blur или уменьшите size</li>
 <li>Панель стала тёмной, добавьте её в blur-background-exclude</li>
 <li>Конфиг не читается, запустите <code>picom</code> в терминале и прочитайте ошибку</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://github.com/yshui/picom">Документация picom</a>, параметры конфига</li>
 <li><a href="https://wiki.archlinux.org/title/Picom">ArchWiki: picom</a>, установка и примеры</li>
</ul>

<h2>Заключение</h2>

<p><code>picom</code> добавляет тени, плавное появление окон и размытие там, где менеджер сам рисует только голые окна. Начните с базового конфига и одного эффекта за раз, проверяйте загрузку системы и исключайте панели. Если нужна максимальная скорость, отключите размытие: остальные эффекты почти не заметны для производительности.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/avtozapusk-v-okonnykh-menedzherakh">Статья про автозапуск приложений</a></small></p>
