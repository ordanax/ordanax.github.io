---
layout: post
title: "Обои и скринсейвер в 2026: как разнообразить рабочий стол"
description: "Как менять обои на Arch Linux: встроенные средства KDE, GNOME и Cinnamon, hyprpaper в Hyprland, nitrogen для X11, автосмена и блокировка экрана через hypridle"
date: 2026-11-29 00:00:00 +0300
permalink: /oboi-i-skreensaver
categories:
  - linux
  - arch linux
  - desktop
tags:
  - arch-linux
  - wallpaper
  - hyprpaper
  - nitrogen
  - screensaver
---
<p>Смена обоев кажется мелочью, но в Linux она зависит от оболочки: KDE и GNOME хранят настройки в своих системах, Hyprland использует отдельную утилиту, а X11 обходится без композитора. Ниже собраны рабочие способы для каждого варианта и настройки блокировки экрана.</p>

<h2>Где хранить изображения</h2>

<pre><code># Каталог для обоев
mkdir -p ~/wallpapers

# Пример структуры
~/wallpapers/dark/
~/wallpapers/light/
~/wallpapers/landscape/

# Проверить размер файла
file ~/wallpapers/landscape/01.jpg</code></pre>

<p>Держите обои в одном каталоге и давайте им понятные имена. Для нескольких мониторов понадобятся изображения подходящей ширины, иначе придётся обрезать картинку и терять часть кадра.</p>

<h2>KDE Plasma</h2>

<pre><code># Применить изображение командой
plasma-apply-wallpaperimage ~/wallpapers/landscape/01.jpg

# Открыть настройки фона
# Параметры системы → Внешний вид → Фон рабочего стола</code></pre>

<p>В Plasma можно выбрать цвет, картинку или слайд-шоу. Для автоматической смены добавьте каталог с изображениями и задайте интервал. Настройки хранятся отдельно для каждого рабочего стола, поэтому проверьте, не выбран ли другой стол, если фон не меняется.</p>

<h2>GNOME</h2>

<pre><code># Светлый вариант фона
gsettings set org.gnome.desktop.background picture-uri 'file:///home/user1/wallpapers/01.jpg'

# Тёмный вариант для тёмной темы
gsettings set org.gnome.desktop.background picture-uri-dark 'file:///home/user1/wallpapers/dark.jpg'

# Режим масштабирования
gsettings set org.gnome.desktop.background picture-options 'zoom'</code></pre>

<p>В GNOME светлый и тёмный варианты фона задаются отдельно. Если при включении тёмной темы картинка не меняется, проверьте ключ <code>picture-uri-dark</code>. Графический способ доступен в разделе «Внешний вид» настроек.</p>

<h2>Hyprland и <code>hyprpaper</code></h2>

<pre><code>sudo pacman -S hyprpaper

# ~/.config/hypr/hyprpaper.conf
preload = ~/wallpapers/landscape/01.jpg
wallpaper = ,~/wallpapers/landscape/01.jpg
splash = false

# Добавить в автозапуск
# ~/.config/hypr/hyprland.conf
exec-once = hyprpaper

# Перезапустить утилиту
pkill hyprpaper &amp;&amp; hyprpaper &amp;</code></pre>

<p>Запись <code>wallpaper = ,путь</code> применяет фон ко всем мониторам. Для отдельного выхода укажите его имя, например <code>wallpaper = DP-1,~/wallpapers/01.jpg</code>. Имена берутся из команды <code>hyprctl monitors</code>.</p>

<pre><code># Проверить процесс
pgrep -a hyprpaper

# Список мониторов
hyprctl monitors | grep -i monitor

# Сменить фон без перезапуска
hyprctl hyprpaper wallpaper "DP-1,~/wallpapers/dark.jpg"</code></pre>

<p>Если фон чёрный, проверьте путь и права пользователя. Утилита запускается до оболочки, поэтому файл должен быть доступен сразу после входа, а не смонтирован позже.</p>

<h2>XFCE и <code>nitrogen</code></h2>

<pre><code>sudo pacman -S nitrogen

# Выбрать файл
nitrogen --set-zoom-fill ~/wallpapers/01.jpg

# Случайный фон из каталога
nitrogen --set-zoom-fill --random ~/wallpapers/

# Восстановить фон после входа
nitrogen --restore</code></pre>

<p>Команду <code>nitrogen --restore</code> добавьте в автозапуск XFCE или в <code>~/.xinitrc</code>. Без неё фон сбросится после перезапуска сеанса, даже если изображение было выбрано в графическом окне.</p>

<h2>Cinnamon</h2>

<pre><code># Указать файл фона
gsettings set org.cinnamon.desktop.background picture-uri 'file:///home/user1/wallpapers/01.jpg'

# Режим масштабирования
gsettings set org.cinnamon.desktop.background picture-options 'zoom'</code></pre>

<p>В Cinnamon можно менять фон правой кнопкой по рабочему столу. Если команда из терминала не сработала, проверьте путь: он должен начинаться с <code>file://</code> и содержать полный путь до файла.</p>

<h2>Автосмена обоев</h2>

<pre><code># Пример скрипта для Hyprland
#!/bin/bash
DIR="$HOME/wallpapers/dark"
FILE=$(find "$DIR" -type f | shuf -n 1)
hyprctl hyprpaper wallpaper ",$FILE"

# Добавить в автозапуск с интервалом
# ~/.config/hypr/hyprland.conf
exec-once = bash ~/.config/hypr/random-wallpaper.sh</code></pre>

<p>Для постоянной смены фона добавьте в скрипт цикл с паузой и запускайте его через <code>exec-once</code>. В KDE и GNOME проще использовать встроенное слайд-шоу, а в X11 подойдёт системный планировщик или собственный сценарий.</p>

<h2>Скринсейвер и блокировка</h2>

<pre><code># Блокировка в KDE через командную строку
qdbus org.kde.ScreenSaver /ScreenSaver Lock

# Блокировка в GNOME
gnome-screensaver-command --lock

# Пустой экран в X11 через xset
xset s 600 60
xset s activate</code></pre>

<p>В Wayland классический скринсейвер с анимацией почти не используется. Вместо него настраивают таймер блокировки и переход монитора в спящий режим через <code>hypridle</code> или встроенные параметры оболочки.</p>

<pre><code># ~/.config/hypr/hypridle.conf
general {
    lock_on_suspend = true
}

listener {
    timeout = 600
    on-timeout = hyprlock
}

# Автозапуск
# ~/.config/hypr/hyprland.conf
exec-once = hypridle</code></pre>

<p>Для блокировки в Hyprland поставьте <code>hyprlock</code>. В systemd можно добавить команды для перехода в спящий режим по таймеру, но не совмещайте несколько источников, иначе блокировка будет срабатывать дважды.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Фон не сохраняется после входа, добавьте команду восстановления в автозапуск</li>
 <li><code>hyprpaper</code> показывает чёрный экран, проверьте путь и имя выхода</li>
 <li>В GNOME не меняется тёмный фон, задайте <code>picture-uri-dark</code></li>
 <li>Изображение обрезано, выберите режим <code>zoom</code> или подберите нужное разрешение</li>
 <li>Блокировка не работает, проверьте службу оболочки и конфликт таймеров</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.hyprland.org/Configuring/Hyprpaper/">Документация Hyprland: обои</a>, настройка выхода</li>
 <li><a href="https://wiki.archlinux.org/title/X_screen_saver">ArchWiki: скринсейвер X11</a>, таймеры и блокировка</li>
</ul>

<h2>Заключение</h2>

<p>Обои в Linux выбирают под оболочку: у KDE и GNOME есть встроенные настройки, в Hyprland нужен <code>hyprpaper</code>, а в X11 помогает <code>nitrogen</code>. Храните изображения в одном каталоге, добавляйте восстановление фона в автозапуск и настраивайте блокировку отдельно от смены картинки.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/xfce-whisker-menu">Статья про меню Whisker в XFCE</a></small></p>
