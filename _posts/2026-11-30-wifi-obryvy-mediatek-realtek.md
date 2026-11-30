---
layout: post
title: "Wi-Fi обрывается: MediaTek MT7921e и Realtek RTL8852CE"
description: "Диагностика обрывов Wi-Fi на ноутбуках с MediaTek и Realtek: питание адаптера, конфликт с Bluetooth, прошивка и выбор диапазона"
date: 2026-11-30 12:00:00 +0300
scheduled: true
permalink: /wifi-obryvy-mediatek-realtek
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - wifi
  - mediatek
  - realtek
---
<p>Обрывы <code>Wi-Fi</code> на свежих ноутбуках часто связаны не с роутером, а с драйвером и настройками питания адаптера. <code>MediaTek</code> <code>MT7921e</code> и <code>Realtek</code> <code>RTL8852CE</code> встречаются в моделях 2022–2024 годов и ведут себя похоже: соединение пропадает через несколько минут простоя или после включения <code>Bluetooth</code>. Ниже порядок проверки от простого к сложному.</p>

<h2>Определить адаптер и драйвер</h2>

<pre><code>lspci -nnk | grep -A3 -i 'network\|wireless'
lsusb | grep -i 'wireless\|bluetooth'
ip -br link
rfkill list</code></pre>

<p>Ключ <code>-nnk</code> показывает идентификаторы устройства и модуль ядра, который за него отвечает. Для <code>MediaTek</code> это обычно <code>mt7921e</code>, для <code>Realtek</code> <code>rtw89_8852ce</code>. Команда <code>rfkill list</code> проверяет, не отключён ли адаптер программно или кнопкой на корпусе.</p>

<h2>Журнал и прошивка</h2>

<pre><code>sudo dmesg | grep -i -E 'mt7921|rtw89|firmware'
journalctl -b -p err | grep -i -E 'wifi|wlan|mt79|rtw'
pacman -Q linux-firmware
sudo pacman -S linux-firmware</code></pre>

<p>Сообщения о неудачной загрузке прошивки указывают на несовпадение версий пакета <code>linux-firmware</code> и ядра. Обновите систему целиком, а не только прошивку: модуль и файл прошивки должны подходить друг другу. После обновления перезагрузитесь, чтобы модуль загрузился заново.</p>

<h2>Энергосбережение</h2>

<pre><code>iw dev
sudo iw dev wlan0 set power_save off
iw dev wlan0 get power_save

nmcli connection modify "SSID" wifi.powersave 2
nmcli connection up "SSID"</code></pre>

<p>Отключение питания адаптера часто убирает пропадания в простое. Команда <code>iw</code> действует до перезагрузки, а настройка <code>wifi.powersave 2</code> сохраняется в профиле <code>NetworkManager</code>. Значение <code>2</code> означает полный отказ от экономии, <code>3</code> включает её обратно.</p>

<h2><code>Bluetooth</code> и диапазон</h2>

<pre><code>nmcli -f IN-USE,SSID,CHAN,SIGNAL dev wifi
rfkill block bluetooth
# проверить Wi-Fi без Bluetooth
rfkill unblock bluetooth</code></pre>

<p>На частоте 2,4 ГГц <code>Bluetooth</code> и <code>Wi-Fi</code> делят один диапазон и мешают друг другу. Если обрывы совпадают с работой наушников или мыши, подключитесь к сети 5 ГГц. Временная блокировка <code>Bluetooth</code> помогает подтвердить причину: при выключенном радиомодуле пропадания должны прекратиться.</p>

<h2>Перезагрузка модуля</h2>

<pre><code>lsmod | grep -E 'mt7921|rtw89'
sudo modprobe -r mt7921e
sudo modprobe mt7921e

# Для Realtek
sudo modprobe -r rtw89_8852ce
sudo modprobe rtw89_8852ce</code></pre>

<p>Перезагрузка модуля возвращает адаптер в рабочее состояние без перезагрузки всей системы. Если после неё связь снова стабильна на несколько часов, проблема почти наверняка в драйвере или питании. Для проверки отключения энергосбережения на уровне ядра можно добавить параметр <code>mt7921e.disable_aspm=1</code> или <code>rtw89_pci.disable_aspm=1</code> в строку загрузки, но только как временный тест.</p>

<h2>Итог</h2>

<p>Сначала обновите ядро и <code>linux-firmware</code>, затем отключите энергосбережение и проверьте сеть 5 ГГц без <code>Bluetooth</code>. Если обрывы остаются, соберите вывод <code>dmesg</code> сразу после пропадания: он понадобится для отчёта разработчикам драйвера. Замена адаптера на внешний <code>USB</code> иногда дешевле, чем ждать исправления в ядре.</p>
