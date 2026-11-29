---
layout: post
title: "Hyprland: автозапуск и окружение без сюрпризов"
description: "Как правильно запускать программы и задавать переменные в Hyprland: exec-once, hyprctl setenv, XDG-переменные, polkit и systemd-юниты пользователя"
date: 2026-11-29 21:08:16 +0300
permalink: /hyprland-avtozapusk-okruzhenie
categories:
  - linux
  - arch linux
  - wayland
tags:
  - arch-linux
  - hyprland
  - wayland
  - systemd
  - autostart
---
<p>Панель запустилась, а сетевой апплет, агент аутентификации и уведомления нет. Или программа стартует, но не видит переменные окружения. В Hyprland за это отвечают две разные вещи: команды автозапуска и переменные сеанса. Ниже разобраны оба механизма и типичные ошибки.</p>

<h2>Команды exec и exec-once</h2>

<pre><code># ~/.config/hypr/hyprland.conf
exec-once = waybar
exec-once = nm-applet --indicator
exec-once = blueman-applet

# Перезапускается при перезагрузке конфига
exec = notifyd</code></pre>

<p><code>exec-once</code> выполняется один раз при входе в сеанс, <code>exec</code> каждый раз при перезапуске Hyprland. Для панели и апплетов нужен первый вариант, иначе после <code>hyprctl reload</code> появятся несколько копий программы.</p>

<h2>Проверка запущенных процессов</h2>

<pre><code># Список процессов с аргументами
pgrep -a waybar
pgrep -a nm-applet

# Все команды автозапуска из конфига
grep -n '^exec' ~/.config/hypr/hyprland.conf

# Дерево процессов сеанса
pstree -p $USER | head -40</code></pre>

<p>Если программа не стартует, запустите её команду вручную из терминала. Так сразу видно ошибку, которая в конфиге остаётся невидимой.</p>

<h2>Переменные окружения</h2>

<pre><code># Обычные переменные
env = QT_QPA_PLATFORM,wayland
env = XCURSOR_SIZE,32
env = GDK_SCALE,1

# Обозначение текущего окружения
env = XDG_CURRENT_DESKTOP,Hyprland</code></pre>

<p>Проверить значение можно через <code>hyprctl getenv имя</code>. Если приложение запущено до правки конфига, перезапустите его, чтобы оно получило новые значения.</p>

<h2>Переменные XDG и порталы</h2>

<p>Многие приложения ищут файлы и открывают диалоги через порталы рабочего стола. Если диалог выбора файла не появляется, проверьте пакеты:</p>

<pre><code>sudo pacman -S xdg-desktop-portal xdg-desktop-portal-hyprland

# Записать в автозапуск
exec-once = /usr/libexec/xdg-desktop-portal-hyprland</code></pre>

<p>Кроме того, полезно задать переменные, которые приложения используют для выбора директорий и окружения:</p>

<pre><code>env = XDG_CURRENT_DESKTOP,Hyprland
env = XDG_SESSION_DESKTOP,Hyprland
env = XDG_SESSION_TYPE,wayland</code></pre>

<h2>Агент аутентификации</h2>

<p>Без polkit-агента не работают привилегированные действия: изменение сети, монтирование дисков, обновление через графические утилиты. Добавьте в автозапуск:</p>

<pre><code>exec-once = /usr/lib/polkit-gnome/polkit-gnome-authentication-agent-1

# Проверка процесса
pgrep -af polkit</code></pre>

<p>В минимальных сборках пакет может отсутствовать, установите <code>polkit-gnome</code> или другой агент, совместимый с вашим окружением.</p>

<h2>Пользовательские systemd-юниты</h2>

<p>Для служб, которые должны жить вне графического сеанса, используйте пользовательские юниты. Пример для агента SSH:</p>

<pre><code># ~/.config/systemd/user/ssh-agent.service
[Unit]
Description=SSH agent

[Service]
Type=simple
ExecStart=/usr/bin/ssh-agent -D -a %t/ssh-agent.socket

[Install]
WantedBy=default.target</code></pre>

<pre><code>systemctl --user daemon-reload
systemctl --user enable --now ssh-agent.service

# Разрешить службы без входа в систему
loginctl enable-linger $USER</code></pre>

<p>Команда <code>loginctl enable-linger</code> нужна, если служба должна работать без активного графического входа. Для обычного рабочего стола достаточно пользовательских юнитов без linger.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Панель дублируется после reload, используйте exec-once вместо exec</li>
 <li>Приложение не видит переменную, перезапустите его после правки конфига</li>
 <li>Диалог выбора файла не открывается, установите портал для Hyprland</li>
 <li>Сетевой апплет не запускается, проверьте команду вручную и имена пакетов</li>
 <li>Служба останавливается при выходе из сеанса, включите linger</li>
</ul>

<h2>Проверка после настройки</h2>

<pre><code>hyprctl reload
hyprctl getenv XDG_CURRENT_DESKTOP
pgrep -a waybar
systemctl --user list-units --type=service --state=running | head -20</code></pre>

<p>Если все процессы на месте, а переменные выдают ожидаемые значения, окружение настроено правильно. Осталось проверить конкретное приложение, с которого началась проблема.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.hyprland.org/Configuring/Variables/">Документация Hyprland: переменные и exec</a>, полный список параметров</li>
 <li><a href="https://wiki.archlinux.org/title/Xdg-desktop-portal">ArchWiki: порталы рабочего стола</a>, диалоги и разрешения</li>
</ul>

<h2>Заключение</h2>

<p>Автозапуск в Hyprland строится на <code>exec-once</code>, а переменные задаются строками <code>env</code>. Для диалогов и фоновых служб добавьте портал и пользовательские юниты systemd. Проверяйте результат через <code>pgrep</code> и <code>hyprctl getenv</code>, чтобы не гадать, что именно не стартовало.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/hyprland-skrinshoty">Статья о скриншотах в Hyprland</a></small></p>
