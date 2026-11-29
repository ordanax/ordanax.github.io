---
layout: post
title: "Автозапуск приложений в оконных менеджерах"
description: "Как настроить автозапуск в i3, Openbox, bspwm и awesome: ~/.xinitrc, autostart, exec и exec_always, systemd user, отладка дублей и порядок запуска"
date: 2026-11-29 21:45:38 +0300
permalink: /avtozapusk-v-okonnykh-menedzherakh
categories:
  - linux
  - arch linux
  - desktop
tags:
  - arch-linux
  - x11
  - systemd
  - window-manager
  - autostart
---
<p>В оконном менеджере автозапуск не централизован: часть программ стартует из <code>~/.xinitrc</code>, часть из конфига менеджера, а часть через пользовательские службы <code>systemd</code>. Если настроить всё сразу, легко получить две панели и двойные уведомления. Ниже разобраны разные места запуска и порядок проверки.</p>

<h2>Три уровня автозапуска</h2>

<ul>
 <li><code>~/.xinitrc</code>, выполняется до старта менеджера при запуске через <code>startx</code></li>
 <li>конфиг менеджера, выполняется вместе с оболочкой</li>
 <li>пользовательские службы <code>systemd</code>, работают без привязки к графическому сеансу</li>
</ul>

<p>Выберите один основной уровень и придерживайтесь его. Для программ, привязанных к рабочему столу, лучше подходит конфиг менеджера. Для фоновых служб, например агента <code>ssh</code>, подходят пользовательские службы <code>systemd</code>.</p>

<h2>Автозапуск в <code>~/.xinitrc</code></h2>

<pre><code>#!/bin/sh
# ~/.xinitrc

feh --bg-fill ~/wallpapers/01.jpg &amp;
picom &amp;
nm-applet &amp;

exec i3</code></pre>

<p>Фоновые команды завершаются символом <code>&amp;</code>, иначе сценарий остановится на первой программе. Строка <code>exec</code> должна быть последней. Если запускать менеджер через менеджер входа, файл <code>~/.xinitrc</code> не читается.</p>

<pre><code># Проверить синтаксис
sh -n ~/.xinitrc

# Запустить сеанс вручную
startx

# Посмотреть запущенные процессы
pgrep -a -E 'picom|nm-applet|feh'</code></pre>

<h2>i3: <code>exec</code> и <code>exec_always</code></h2>

<pre><code># ~/.config/i3/config
exec --no-startup-id nm-applet
exec --no-startup-id picom
exec_always --no-startup-id ~/.config/i3/bar.sh</code></pre>

<p>Команда <code>exec</code> выполняется один раз при старте i3, а <code>exec_always</code> и после перезапуска менеджера. Флаг <code>--no-startup-id</code> убирает лишние сообщения от X11. Панель и композитор чаще записывают через <code>exec_always</code>, чтобы они не исчезали после <code>restart</code>.</p>

<h2>Openbox: файл <code>autostart</code></h2>

<pre><code># ~/.config/openbox/autostart
tint2 &amp;
nm-applet &amp;
feh --bg-fill ~/wallpapers/01.jpg &amp;
picom &amp;</code></pre>

<p>Каждая команда завершается символом <code>&amp;</code>. После правки файла перезапустите Openbox командой <code>openbox --reconfigure</code>. Если программа не стартует, выполните её строку в терминале и посмотрите сообщение.</p>

<h2>bspwm: команды в <code>bspwmrc</code></h2>

<pre><code>#!/bin/bash
# ~/.config/bspwm/bspwmrc

picom &amp;
nm-applet &amp;
~/.config/polybar/launch.sh &amp;

bspc config window_gap 10</code></pre>

<p>Файл <code>bspwmrc</code> нужно делать исполняемым сценарием, поэтому команды в нём выполняются по порядку. Добавьте <code>&amp;</code> ко всем долгоживущим программам, иначе конфиг не дойдёт до настроек окон. После правки перезапустите менеджер через <code>bspc control --reload-rules</code> или полный вход заново.</p>

<h2>awesome: запуск программ</h2>

<pre><code>-- ~/.config/awesome/rc.lua
awful.spawn.with_shell("picom")
awful.spawn.with_shell("nm-applet")
awful.spawn.with_shell("~/.config/awesome/autostart.sh")</code></pre>

<p>В awesome для запуска программ используется <code>awful.spawn</code>. Отдельный сценарий удобен, когда команд несколько: его можно править без изменений основного конфига на <code>Lua</code>. Проверьте синтаксис через <code>lua -e "assert(loadfile(...))"</code> перед перезапуском.</p>

<h2>Пользовательские службы <code>systemd</code></h2>

<pre><code># ~/.config/systemd/user/ssh-agent.service
[Unit]
Description=SSH agent

[Service]
Type=simple
ExecStart=/usr/bin/ssh-agent -D -a %t/ssh-agent.socket

[Install]
WantedBy=default.target</code></pre>

<pre><code># Включить службу
systemctl --user daemon-reload
systemctl --user enable --now ssh-agent.service

# Проверить состояние
systemctl --user status ssh-agent.service</code></pre>

<p>Служба начинает работу после входа пользователя и не зависит от выбора менеджера. Это удобно для агентов, синхронизации и фоновых демонов. Графические программы лучше оставлять в конфиге менеджера, чтобы не смешивать уровни.</p>

<h2>Порядок запуска</h2>

<pre><code># Пример безопасного порядка
feh --bg-fill ~/wallpapers/01.jpg &amp;
picom &amp;
(sleep 2 &amp;&amp; polybar --reload main) &amp;
nm-applet &amp;</code></pre>

<p>Панель иногда появляется до композитора и рисуется неправильно. Небольшая задержка через <code>sleep</code> решает проблему без сложных зависимостей. Не злоупотребляйте задержками: если программа стартует медленно, лучше найти причину.</p>

<h2>Дубли и конфликты</h2>

<pre><code># Найти дубли процессов
pgrep -a polybar
pgrep -a tint2
pgrep -a picom

# Проверить все места запуска
grep -R 'polybar\\|picom\\|nm-applet' ~/.config/i3 ~/.config/bspwm ~/.config/openbox ~/.config/awesome ~/.xinitrc 2&gt;/dev/null</code></pre>

<p>Поиск по конфигам быстро покажет, где программа прописана дважды. Оставьте один источник. Если панель дублируется после перезапуска менеджера, проверьте разницу между <code>exec</code> и <code>exec_always</code>.</p>

<h2>Отладка</h2>

<pre><code># Записать вывод команды в журнал
nm-applet &gt;&gt; ~/autostart.log 2&gt;&amp;1 &amp;

# Проверить журнал
tail -30 ~/autostart.log

# Посмотреть ошибки сеанса
journalctl --user -b | grep -i -E 'i3|openbox|bspwm|awesome' | tail -40</code></pre>

<p>Перенаправление вывода в файл помогает, когда программа молча завершается. Запустите команду вручную с тем же перенаправлением и сравните результат. Большинство ошибок связаны с неверным путём или отсутствующим пакетом.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Программа не стартует, проверьте команду и путь к сценарию</li>
 <li>Панель дублируется, найдите все упоминания в конфигах</li>
 <li>Сценарий зависает, добавьте <code>&amp;</code> к фоновой команде</li>
 <li>Служба <code>systemd</code> не включается, выполните <code>daemon-reload</code></li>
 <li>После перезапуска <code>i3</code> пропал композитор, замените <code>exec</code> на <code>exec_always</code></li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Autostarting">ArchWiki: автозапуск</a>, разные способы запуска</li>
 <li><a href="https://wiki.archlinux.org/title/Systemd/User">ArchWiki: пользовательские службы <code>systemd</code></a>, примеры юнитов</li>
</ul>

<h2>Заключение</h2>

<p>Автозапуск в оконных менеджерах удобно держать в одном месте: в <code>~/.xinitrc</code> для ручного запуска, в конфиге менеджера для графических программ и в пользовательских службах <code>systemd</code> для фоновых агентов. Проверяйте процессы после входа и ищите дубли в конфигах. Так сеанс будет стартовать предсказуемо при любой смене менеджера.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/perekhod-mezhdu-x11-menedzherami">Статья о переключении менеджеров</a></small></p>
