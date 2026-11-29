---
layout: post
title: "Передача файлов по Bluetooth на Arch Linux: OBEX"
description: "Как отправлять и принимать файлы по Bluetooth через bluetoothctl, obexctl и gnome-user-share: сопряжение, каталог приёма и типичные ошибки"
date: 2026-11-29 21:03:30 +0300
permalink: /bluetooth-peredacha-fajlov
categories:
  - linux
  - arch linux
  - bluetooth
tags:
  - arch-linux
  - bluetooth
  - obex
  - bluez
  - file transfer
---
<p>Отправить фотографию с телефона на компьютер можно без кабеля и без облачного сервиса. Для этого Bluetooth использует протокол OBEX, а в Arch Linux есть несколько способов принять файл. Ниже рабочая схема через инструменты BlueZ и графические оболочки.</p>

<h2>Установка нужных пакетов</h2>

<pre><code># Базовый стек Bluetooth и утилиты
sudo pacman -S bluez bluez-utils

# Клиент OBEX из состава bluez-utils
obexctl --help

# Для GNOME дополнительно
sudo pacman -S gnome-user-share</code></pre>

<p>Команда <code>obexctl</code> входит в пакет <code>bluez-utils</code>. Если её нет, проверьте версию пакета и переустановите его. Для окружения KDE можно использовать встроенную утилиту обмена файлами, она тоже работает через OBEX.</p>

<h2>Сопряжение устройств</h2>

<pre><code>bluetoothctl power on
bluetoothctl scan on
bluetoothctl pair МАС-АДРЕС
bluetoothctl trust МАС-АДРЕС
bluetoothctl connect МАС-АДРЕС</code></pre>

<p>Без флага доверия телефон может запросить подтверждение при каждой передаче. Проверить состояние можно через <code>bluetoothctl info МАС-АДРЕС</code>.</p>

<h2>Приём файла через obexctl</h2>

<p>Запустите интерактивную утилиту и включите режим приёма:</p>

<pre><code>obexctl

# Внутри obexctl
register
show
accept</code></pre>

<p>Команда <code>register</code> регистрирует агента, <code>show</code> показывает активные сессии, а <code>accept</code> разрешает входящий файл. Принятые файлы по умолчанию попадают в каталог <code>~/Downloads</code> или в папку, указанную в настройках оболочки.</p>

<h2>Отправка файла с компьютера</h2>

<pre><code># В obexctl после подключения к телефону
connect МАС-АДРЕС
send /путь/к/файлу.jpg
quit</code></pre>

<p>На телефоне может появиться запрос на подтверждение. Если устройство не поддерживает отправку файлов, команда завершится ошибкой, но приём обычно работает.</p>

<h2>Графический способ</h2>

<p>В GNOME установите <code>gnome-user-share</code> и включите в настройках Bluetooth пункт о приёме файлов. Затем компьютер виден телефону как устройство для обмена. В KDE похожая функция есть в настройках Bluetooth и в приложении «Обмен файлами».</p>

<h2>Частые проблемы</h2>

<h3>Файл не приходит</h3>
<p>Проверьте, что агент OBEX зарегистрирован, а устройство доверено. Посмотрите журнал через <code>journalctl --user -u obex</code> и убедитесь, что телефон не отклонил передачу.</p>

<h3>Принятый файл непонятно где</h3>
<p>Проверьте каталог загрузок и настройки оболочки. В <code>~/.config/user-dirs.dirs</code> указаны пути, которые используют графические приложения.</p>

<h3>Передача обрывается</h3>
<p>Поднесите устройства ближе и отключите большие файлы на время теста. Большой размер и помехи в диапазоне 2,4 гигагерц часто прерывают обмен.</p>

<h3>Устройство не видит компьютер</h3>
<p>Проверьте видимость адаптера через <code>bluetoothctl show</code> и включите discoverable на время сопряжения. Завершив настройку, режим видимости можно выключить.</p>

<h2>Полезные команды</h2>

<ul>
 <li><code>bluetoothctl devices</code>, список сопряжённых устройств</li>
 <li><code>bluetoothctl info МАС-АДРЕС</code>, доверие и состояние</li>
 <li><code>obexctl</code>, интерактивный клиент передачи файлов</li>
 <li><code>journalctl --user -u obex</code>, журнал агента</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Bluetooth">ArchWiki: Bluetooth</a>, передача файлов и OBEX</li>
 <li><a href="https://wiki.archlinux.org/title/List_of_applications/Utilities">ArchWiki: утилиты</a>, инструменты для обмена файлами</li>
</ul>

<h2>Заключение</h2>

<p>Для разового обмена файлами достаточно сопрячь устройства и запустить <code>obexctl</code>. Если компьютер используется для приёма постоянно, удобнее включить функцию в настройках графической оболочки. Проверьте доверие и каталог приёма, и передача файлов по Bluetooth перестанет зависеть от удачи.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/bluetooth-tihij-zvuk">Статья о тихом Bluetooth-звуке</a></small></p>
