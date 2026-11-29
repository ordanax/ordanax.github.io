---
layout: post
title: "GDM или SDDM не запускается: ошибка юнита и автологин"
description: "Что делать, если после загрузки нет меню входа: Unit file gdm.service does not exist, проверка graphical.target, журналы менеджера и настройка автологина"
date: 2026-11-29 00:00:00 +0300
permalink: /gdm-sddm-ne-zapuskaetsya
categories:
  - linux
  - arch linux
  - desktop
tags:
  - arch-linux
  - systemd
  - gdm
  - sddm
  - autologin
---
<p>После обновления или смены оболочки компьютер загружается в консоль, а вместо меню входа остаётся чёрный экран. Одна из частых ошибок: «Unit file gdm.service does not exist». Ниже порядок проверки, который помогает вернуть графический вход без переустановки.</p>

<h2>Шаг 1: проверьте, установлен ли менеджер входа</h2>

<pre><code># Ошибка, с которой всё начинается
systemctl status display-manager

# Установленные пакеты
pacman -Q | grep -E '^(gdm|sddm|lightdm) '

# Доступные юниты
systemctl list-unit-files | grep -E 'gdm|sddm|lightdm|display-manager'</code></pre>

<p>Если пакет <code>gdm</code> не установлен, systemd не может найти юнит с таким именем. Установите нужный пакет:</p>

<pre><code>sudo pacman -S gdm
sudo systemctl enable gdm.service

# Или для KDE
sudo pacman -S sddm
sudo systemctl enable sddm.service</code></pre>

<p>Не включайте два менеджера одновременно. Проверьте, что активен только один, иначе они будут конфликтовать за экран.</p>

<h2>Шаг 2: проверьте целевой режим загрузки</h2>

<pre><code># Текущий режим
systemctl get-default

# Должно быть graphical.target
sudo systemctl set-default graphical.target

# Подробности о целевом режиме
systemctl status graphical.target</code></pre>

<p>Если система загружается в <code>multi-user.target</code>, графический сеанс не запускается сам по себе. Команда <code>systemctl set-default</code> меняет режим навсегда, а <code>systemctl isolate graphical.target</code> позволяет проверить его без перезагрузки.</p>

<h2>Шаг 3: посмотрите журнал</h2>

<pre><code># Журнал за текущую загрузку
journalctl -b -u gdm --no-pager | tail -60
journalctl -b -u sddm --no-pager | tail -60

# Все ошибки загрузки
journalctl -b -p err --no-pager | tail -40

# Общий статус
systemctl status display-manager -l</code></pre>

<p>В журнале обычно видно причину: отсутствующий сеанс, ошибка драйвера или незапустившийся D-Bus. Если сообщение говорит о несуществующем сервисе, вернитесь к шагу 1 и проверьте точное имя юнита.</p>

<h2>Шаг 4: проверьте файлы сеансов</h2>

<pre><code># Доступные сеансы
ls /usr/share/xsessions/
ls /usr/share/wayland-sessions/

# Символическая ссылка менеджера
ls -l /etc/systemd/system/display-manager.service

# Содержимое ссылки
cat /etc/systemd/system/display-manager.service</code></pre>

<p>Ссылка <code>display-manager.service</code> должна указывать на установленный менеджер. Если она ведёт на удалённый пакет, удалите её и заново включите нужный юнит через <code>systemctl enable</code>.</p>

<h2>Автологин в SDDM</h2>

<pre><code># /etc/sddm.conf.d/autologin.conf
[Autologin]
User=имя_пользователя
Session=plasma.desktop

# Перезапустить менеджер
sudo systemctl restart sddm</code></pre>

<p>Имя сеанса берётся из файлов в каталоге <code>/usr/share/xsessions</code>. Для Wayland-сеанса укажите соответствующий файл из <code>/usr/share/wayland-sessions</code>. Если автологин не срабатывает, проверьте имя пользователя и права на конфиг.</p>

<h2>Автологин в GDM</h2>

<pre><code># /etc/gdm/custom.conf
[Daemon]
AutomaticLoginEnable=true
AutomaticLogin=имя_пользователя

# Проверить применение
sudo systemctl restart gdm</code></pre>

<p>Файл должен принадлежать root и иметь обычные права чтения. После правки перезапустите менеджер или перезагрузитесь. Автологин удобен на домашнем компьютере, но не подходит для машин с общим доступом.</p>

<h2>Если экран чёрный после входа</h2>

<p>Менеджер работает, но сеанс не стартует. Проверьте драйвер и переменные окружения:</p>

<pre><code># Выйти в консоль и запустить сеанс вручную
Hyprland 2&gt;&amp;1 | tee ~/session.log
startplasma-x11 2&gt;&amp;1 | tee ~/session.log

# Проверить драйвер
lsmod | grep -E 'nvidia|amdgpu|i915'</code></pre>

<p>Для NVIDIA помогают переменные <code>GBM_BACKEND</code> и <code>WLR_NO_HARDWARE_CURSORS</code>, описанные в статье о чёрном экране Hyprland. Если ручной запуск работает, причина в конфиге менеджера входа, а не в оболочке.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>«Unit file gdm.service does not exist», установите пакет gdm</li>
 <li>Загрузка в консоль, задайте <code>graphical.target</code> по умолчанию</li>
 <li>Меню входа мигает и исчезает, посмотрите <code>journalctl -b -u sddm</code></li>
 <li>Автологин не работает, проверьте имя сеанса и пользователя</li>
 <li>Несколько менеджеров включены, оставьте только один</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Display_manager">ArchWiki: менеджеры входа</a>, настройка и автологин</li>
 <li><a href="https://wiki.archlinux.org/title/GDM">ArchWiki: GDM</a>, устранение проблем</li>
</ul>

<h2>Заключение</h2>

<p>Ошибка с отсутствующим юнитом почти всегда означает, что пакет менеджера входа не установлен или включён не тот сервис. Проверьте <code>systemctl status display-manager</code>, целевой режим и журнал загрузки. Когда вход заработает, добавьте автологин при необходимости, но только на доверенном компьютере.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/kde-plasma-bazovye-nastrojki">Статья про настройки KDE Plasma</a></small></p>
