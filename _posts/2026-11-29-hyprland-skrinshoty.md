---
layout: post
title: "Скриншоты в Hyprland: grim, slurp и буфер обмена"
description: "Как делать скриншоты в Hyprland и копировать их в буфер обмена: grim, slurp, swappy и wl-copy, привязки клавиш и работа с несколькими мониторами"
date: 2026-11-29 21:07:29 +0300
permalink: /hyprland-skrinshoty
categories:
  - linux
  - arch linux
  - wayland
tags:
  - arch-linux
  - hyprland
  - wayland
  - screenshot
  - clipboard
---
<p>Привычная команда снимка экрана на X11 в Wayland не работает: нет доступа к корневому окну. В Hyprland для этого используются специальные утилиты, которые получают изображение напрямую от композитора. Ниже рабочий набор для быстрого снимка, выделения области и копирования в буфер обмена.</p>

<h2>Установка утилит</h2>

<pre><code>sudo pacman -S grim slurp wl-clipboard swappy

# Проверить установку
grim --help | head -5
wl-copy --help | head -5</code></pre>

<p><code>grim</code> делает снимок, <code>slurp</code> позволяет выделить область мышью, <code>wl-copy</code> кладёт данные в буфер обмена Wayland, а <code>swappy</code> открывает редактор с возможностью подписать снимок.</p>

<h2>Снимок всего экрана</h2>

<pre><code># Сохранить в файл с датой в имени
grim ~/Pictures/screen-$(date +%F-%H%M%S).png

# Сразу скопировать в буфер обмена
grim - | wl-copy

# Проверить содержимое буфера
wl-paste | file -</code></pre>

<p>Первый вариант создаёт файл, второй позволяет вставить изображение в браузер или мессенджер без сохранения. Команда <code>wl-paste</code> показывает, что именно лежит в буфере.</p>

<h2>Выделенная область</h2>

<pre><code># Выбрать область мышью и сохранить
grim -g "$(slurp)" ~/screen.png

# Выбрать область и скопировать
grim -g "$(slurp)" - | wl-copy

# Снимок активного окна по его координатам
GEOM=$(hyprctl activewindow -j | jq -r '"\(.at[0]),\(.at[1]) \(.size[0])x\(.size[1])"')
grim -g "$GEOM" ~/window.png</code></pre>

<p>Если выделение не появляется, проверьте, что <code>slurp</code> установлен и запущен в том же сеансе Wayland. Для работы через SSH понадобится доступ к переменным сеанса.</p>

<h2>Привязки в Hyprland</h2>

<pre><code># ~/.config/hypr/hyprland.conf
bind = , Print, exec, grim - | wl-copy
bind = SHIFT, Print, exec, grim -g "$(slurp)" - | wl-copy
bind = CTRL, Print, exec, grim -g "$(slurp)" ~/snap.png

# Редактор с рамкой и стрелками
bind = ALT, Print, exec, grim -g "$(slurp)" - | swappy -f -</code></pre>

<p>Обычная клавиша Print копирует весь экран, с модификатором Shift выделяет область, а Ctrl сохраняет файл. Команды в конфиге выполняются через оболочку, поэтому кавычки и знак доллара должны быть экранированы правильно.</p>

<h2>Несколько мониторов</h2>

<pre><code># Список выходов
grim -t

# Снимок конкретного монитора
grim -o DP-1 ~/monitor.png</code></pre>

<p>Имена выходов берутся из <code>hyprctl monitors</code> или вывода <code>grim -t</code>. Если изображение получилось чёрным на NVIDIA, проверьте переменные рендеринга из статьи о чёрном экране Hyprland.</p>

<h2>Редактор swappy</h2>

<p>Запустите <code>swappy -f файл.png</code>, чтобы обрезать снимок, добавить стрелки и текст. Готовое изображение можно сохранить или сразу скопировать в буфер через меню приложения. Для быстрой отправки в чат достаточно связки <code>slurp</code> и <code>wl-copy</code> без редактора.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Команда не находит wl-copy, установите wl-clipboard</li>
 <li>Буфер обмена пуст после копирования, проверьте, что сеанс Wayland активен</li>
 <li>Выделение не работает, проверьте slurp и права на запуск</li>
 <li>Снимок чёрный на NVIDIA, проверьте переменные GBM и драйвер</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.hyprland.org/Useful-Utility-Tools/">Документация Hyprland: утилиты</a>, снимки экрана и буфер обмена</li>
 <li><a href="https://wiki.archlinux.org/title/Screen_capture">ArchWiki: Screen capture</a>, инструменты для Wayland</li>
</ul>

<h2>Заключение</h2>

<p>Для повседневных задач достаточно связки <code>grim</code>, <code>slurp</code> и <code>wl-copy</code>: одна команда копирует весь экран, другая выделяет область. Добавьте привязки в конфиг Hyprland и проверьте результат через <code>wl-paste</code>, чтобы убедиться, что изображение действительно попало в буфер обмена.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/qt-platform-plugin-wayland">Статья об ошибке Qt-плагина</a></small></p>
