---
layout: post
title: "bluetooth.service запущен, но адаптер NotReady"
description: "Что делать, если bluetoothctl показывает NotReady: rfkill, отсутствующие прошивки, AutoEnable и инициализация адаптера в Arch Linux"
date: 2026-11-29 20:59:12 +0300
permalink: /bluetooth-notready
categories:
  - linux
  - arch linux
  - bluetooth
tags:
  - arch-linux
  - bluetooth
  - firmware
  - rfkill
  - bluez
---
<p>Служба Bluetooth активна, а <code>bluetoothctl</code> отвечает, что адаптер находится в состоянии NotReady. Устройства не видны, сканирование не начинается. Разберём причины по порядку, от самой простой к более редким.</p>

<h2>Шаг 1: проверьте блокировку rfkill</h2>

<pre><code>rfkill list bluetooth

# Разблокировать, если есть soft blocked
sudo rfkill unblock bluetooth

# Включить питание адаптера
bluetoothctl power on
bluetoothctl show</code></pre>

<p>Soft blocked снимается командой, hard blocked означает аппаратный переключатель или кнопку на ноутбуке. Если адаптер по-прежнему не отвечает, переходите к журналу.</p>

<h2>Шаг 2: посмотрите журнал и прошивки</h2>

<pre><code># Сообщения службы
journalctl -u bluetooth -n 100 --no-pager

# Сообщения ядра
sudo dmesg | grep -i -E 'bluetooth|btusb|firmware|rtl|mt79'

# Установленные прошивки
pacman -Q linux-firmware</code></pre>

<p>Для адаптеров Realtek и MediaTek прошивки поставляются пакетом <code>linux-firmware</code>. Если в журнале видно «firmware failed to load», обновите пакет и перезагрузитесь. На новых адаптерах может требоваться свежее ядро.</p>

<h2>Шаг 3: включите автовключение</h2>

<pre><code># /etc/bluetooth/main.conf
[General]
AutoEnable=true</code></pre>

<p>После правки перезапустите службу через <code>sudo systemctl restart bluetooth</code> и проверьте <code>bluetoothctl show</code>. Состояние должно смениться на <code>on</code>.</p>

<h2>Шаг 4: проверьте, видит ли ядро адаптер</h2>

<pre><code># USB-устройства
lsusb | grep -i bluetooth

# Внутренние устройства PCI
lspci -nnk | grep -i -A3 network

# Драйвер в ядре
lsmod | grep -E 'btusb|btrtl|btintel|btmrvl'</code></pre>

<p>Если адаптер отсутствует в списках, проблема на уровне железа или прошивки. Если устройство видно, но модуль не загружен, проверьте журнал ядра на ошибки при инициализации.</p>

<h2>Шаг 5: перезапустите стек</h2>

<pre><code>sudo systemctl stop bluetooth
sudo modprobe -r btusb
sudo modprobe btusb
sudo systemctl start bluetooth

bluetoothctl list
bluetoothctl show</code></pre>

<p>Перезагрузка модуля помогает, если адаптер завис после сна или смены ядра. Если команда <code>modprobe -r</code> сообщает, что модуль используется, сначала остановите службу, как в примере.</p>

<h2>Частые ошибки</h2>

<ul>
 <li>Адаптер заблокирован через rfkill, проверьте обе строки soft и hard</li>
 <li>Нет прошивки для адаптера, установите или обновите linux-firmware</li>
 <li>Служба запущена, но питание выключено, включите через bluetoothctl power on</li>
 <li>Старый адаптер не поддерживает новую версию BlueZ, попробуйте другое ядро</li>
</ul>

<h2>Проверка после исправления</h2>

<pre><code>bluetoothctl show
bluetoothctl scan on

# Должны появиться устройства рядом
bluetoothctl devices</code></pre>

<p>Когда сканирование показывает устройства, проблема решена. Дальше можно возвращаться к сопряжению наушников и настройке профилей звука.</p>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Bluetooth">ArchWiki: Bluetooth</a>, инициализация адаптера и устранение неисправностей</li>
 <li><a href="https://wiki.archlinux.org/title/Rfkill">ArchWiki: Rfkill</a>, блокировки радиоустройств</li>
</ul>

<h2>Заключение</h2>

<p>Состояние NotReady почти всегда означает, что адаптер заблокирован, обесточен или не получил прошивку. Начните с <code>rfkill</code> и <code>bluetoothctl show</code>, затем проверьте журнал ядра. Если в нём есть ошибка прошивки, обновление <code>linux-firmware</code> решает проблему чаще всего.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/bluetooth-kachestvo-i-mikrofon">Статья про качество Bluetooth</a></small></p>
