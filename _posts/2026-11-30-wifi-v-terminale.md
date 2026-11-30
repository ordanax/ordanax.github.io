---
layout: post
title: "Wi-Fi из терминала: iwctl, wpa_supplicant и nmcli"
description: "Три способа подключиться к беспроводной сети без графики: интерактивный iwctl, конфиг wpa_supplicant и команды nmcli"
date: 2026-11-30 12:25:00 +0300
scheduled: true
permalink: /wifi-v-terminale
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - wifi
  - iwd
  - networkmanager
---
<p>На минимальной установке и на сервере без рабочего стола графической панели нет. Подключиться к беспроводной сети всё равно можно: в системе есть интерактивный <code>iwctl</code>, консольный <code>wpa_supplicant</code> и <code>nmcli</code>, если установлен <code>NetworkManager</code>. Выбирать нужно один инструмент, а не запускать все сразу.</p>

<h2><code>iwctl</code></h2>

<pre><code>sudo iwctl
device list
station wlan0 scan
station wlan0 get-networks
station wlan0 connect "SSID"
station wlan0 show
exit</code></pre>

<p>После команды <code>connect</code> утилита запросит пароль. Если сеть скрыта, используйте <code>station wlan0 connect-hidden "SSID"</code>. Команда <code>show</code> показывает состояние подключения и полученный адрес. Выход из интерактивной оболочки не разрывает соединение.</p>

<h2><code>wpa_supplicant</code></h2>

<pre><code>wpa_passphrase "SSID" "пароль" | sudo tee /etc/wpa_supplicant/wpa_supplicant-wlan0.conf
sudo wpa_supplicant -B -i wlan0 -c /etc/wpa_supplicant/wpa_supplicant-wlan0.conf
sudo dhcpcd wlan0
iw dev wlan0 link</code></pre>

<p>Файл конфигурации содержит хеш пароля и закомментированную строку с самим паролем. Удалите строку, начинающуюся с <code>#psk=</code>, чтобы не хранить секрет открытым текстом. Пароль во втором аргументе команды также попадёт в историю оболочки, поэтому на общей машине вызовите <code>wpa_passphrase "SSID"</code> и введите ключ по запросу. Ключ <code>-B</code> запускает службу в фоне, а <code>dhcpcd</code> получает адрес. Проверка <code>iw dev wlan0 link</code> показывает качество сигнала и скорость.</p>

<h2><code>nmcli</code></h2>

<pre><code>nmcli device wifi list
nmcli device wifi connect "SSID" --ask
nmcli connection show --active
nmcli device status</code></pre>

<p>Ключ <code>--ask</code> запрашивает пароль без сохранения в истории оболочки. Если профиль уже создан, достаточно <code>nmcli connection up "SSID"</code>. Команда <code>device status</code> показывает, какой интерфейс управляется и не отключён ли он.</p>

<h2>Что выбрать</h2>

<p>Для разового подключения на установочном носителе хватит <code>iwctl</code>. Если система собрана вручную и не использует <code>NetworkManager</code>, берите <code>wpa_supplicant</code> с <code>dhcpcd</code>. На обычном рабочем столе с <code>NetworkManager</code> проще <code>nmcli</code>. Не запускайте <code>iwd</code> и <code>wpa_supplicant</code> одновременно: они будут бороться за один адаптер.</p>

<h2>Если сеть не находится</h2>

<pre><code>rfkill list
ip link set wlan0 up
iw dev
dmesg | grep -i firmware</code></pre>

<p>Проверьте блокировку <code>rfkill</code>, состояние интерфейса и сообщения о прошивке. Если адаптер не появился в <code>ip link</code>, проблема на уровне драйвера, а не пароля. Для сетей 5 ГГц убедитесь, что адаптер и регион поддерживают нужные каналы.</p>

<h2>Итог</h2>

<p>Все три способа решают одну задачу, но рассчитаны на разный уровень системы. Начните с <code>iwctl</code>, если нужно подключиться прямо сейчас. Для постоянной настройки выберите тот менеджер, который уже используется в системе, и не дублируйте его другим клиентом.</p>
