---
layout: post
title: "Hyprland с нуля: первый конфиг с комфортом"
description: "Как написать первый рабочий конфиг Hyprland: мониторы, клавиши, группы окон, автозапуск и подключение waybar без лишних догадок"
date: 2026-11-29 21:04:57 +0300
permalink: /hyprland-pervyj-konfig
categories:
  - linux
  - arch linux
  - wayland
tags:
  - arch-linux
  - hyprland
  - wayland
  - waybar
  - config
---
<p>После установки Hyprland появляется рабочий стол без панели и привычных сочетаний клавиш. Это нормально: композитор по умолчанию почти не настроен. Ниже собран минимальный конфиг, с которым можно работать, а затем расширять его под свои привычки.</p>

<h2>Установка и каталог конфигурации</h2>

<pre><code>sudo pacman -S hyprland waybar wofi kitty
mkdir -p ~/.config/hypr ~/.config/waybar

# Пример конфига из пакета
cp /usr/share/hyprland/hyprland.conf ~/.config/hypr/hyprland.conf</code></pre>

<p>Файл <code>hyprland.conf</code> читается при каждом запуске. Проверить синтаксис без перезапуска сеанса можно через <code>hyprctl reload</code>.</p>

<h2>Мониторы</h2>

<pre><code># Имя, разрешение, положение, масштаб
monitor=DP-1,2560x1440@120,0x0,1
monitor=HDMI-A-1,1920x1080@60,2560x0,1

# Узнать имена выходов
hyprctl monitors</code></pre>

<p>Имена берите из вывода <code>hyprctl monitors</code>, а не из догадок. Если второй монитор остаётся чёрным, проверьте кабель и поддержку частоты.</p>

<h2>Общие настройки</h2>

<pre><code>general {
    gaps_in = 5
    gaps_out = 10
    border_size = 2
    col.active_border = rgba(88c0d0ee)
    col.inactive_border = rgba(4c566aee)
}

decoration {
    rounding = 10
    blur {
        enabled = true
        size = 4
        pass = 2
    }
}

animations {
    enabled = true
}</code></pre>

<p>Размытие и анимации красиво выглядят, но на слабом графическом процессоре отнимают ресурсы. Если интерфейс подтормаживает, отключите блок <code>blur</code> первым.</p>

<h2>Привязки клавиш</h2>

<pre><code>$mainMod = SUPER

# Терминал
bind = $mainMod, Return, exec, kitty

# Запуск приложений
bind = $mainMod, Q, exec, wofi --show drun

# Закрытие окна
bind = $mainMod, Q, killactive,
bind = $mainMod SHIFT, Q, exit,

# Переключение окон
bind = $mainMod, left, movefocus, l
bind = $mainMod, right, movefocus, r

# Рабочие столы
bind = $mainMod, 1, workspace, 1
bind = $mainMod, 2, workspace, 2
bind = $mainMod SHIFT, 1, movetoworkspace, 1

# Перемещение окна мышью
bindm = $mainMod, mouse:272, movewindow
bindm = $mainMod, mouse:273, resizewindow</code></pre>

<p>Переменная <code>$mainMod</code> позволяет заменить модификатор в одном месте. Если клавиши не срабатывают, проверьте раскладку и конфликты с привязками самого приложения.</p>

<h2>Автозапуск</h2>

<pre><code>exec-once = waybar
exec-once = nm-applet --indicator
exec-once = blueman-applet
exec-once = /usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1</code></pre>

<p>Команды из <code>exec-once</code> выполняются один раз при входе. Обычный <code>exec</code> подходит для программ, которые нужно перезапускать вместе с перезагрузкой конфига. Проверить, запустилась ли программа, можно через <code>pgrep -a waybar</code>.</p>

<h2>Минимальный конфиг waybar</h2>

<p>Создайте файл <code>~/.config/waybar/config</code>:</p>

<pre><code>{
    "layer": "top",
    "position": "top",
    "modules-left": ["hyprland/workspaces"],
    "modules-center": ["hyprland/window"],
    "modules-right": ["cpu", "memory", "network", "battery", "clock"],
    "clock": {
        "format": "{:%H:%M}"
    }
}</code></pre>

<p>И добавьте стиль в <code>~/.config/waybar/style.css</code>:</p>

<pre><code>* {
    font-family: sans-serif;
    font-size: 13px;
}

#waybar {
    background: #2e3440;
    color: #d8dee9;
}</code></pre>

<p>Перезапустите панель через <code>pkill waybar &amp;&amp; waybar &amp;</code>. Если модули не появились, проверьте имена в выводе <code>waybar -m</code> и установку необходимых пакетов.</p>

<h2>Проверка и отладка</h2>

<pre><code># Перечитать конфиг Hyprland
hyprctl reload

# Список окон и рабочих столов
hyprctl clients
hyprctl workspaces

# Журнал при запуске
hyprctl version</code></pre>

<p>Если после правки сеанс упал, зайдите в консоль и исправьте файл, затем запустите Hyprland заново. Чтобы не потерять рабочий вариант, храните копию конфига рядом с основным файлом.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.hyprland.org/Configuring/Configuring-Hyprland/">Документация Hyprland: конфигурация</a>, все доступные параметры</li>
 <li><a href="https://github.com/Alexays/Waybar">Документация Waybar</a>, модули и стили</li>
</ul>

<h2>Заключение</h2>

<p>Первый конфиг Hyprland собирается из четырёх частей: мониторы, поведение окон, привязки и автозапуск. Начните с минимального набора, проверяйте каждую правку через <code>hyprctl reload</code> и только потом добавляйте эффекты. Так сеанс останется рабочим, а конфиг будет понятным.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/razmytye-prilozheniya-wayland">Статья о масштабировании в Wayland</a></small></p>
