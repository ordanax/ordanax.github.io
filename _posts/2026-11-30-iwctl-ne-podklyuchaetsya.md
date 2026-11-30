---
layout: post
title: "iwctl не подключается: разбор ошибок iwd"
description: "Как проверить состояние адаптера в iwd, найти причину ошибки Network is unreachable и настроить DHCP без NetworkManager"
date: 2026-11-30 12:05:00 +0300
scheduled: true
permalink: /iwctl-ne-podklyuchaetsya
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - iwd
  - wifi
  - network
---
<p><code>iwd</code> меньше, чем <code>NetworkManager</code>, и не тянет графических зависимостей. Зато ошибки он показывает короче, и новичку бывает непонятно, на каком шаге всё остановилось. Ниже разобраны два частых случая: адаптер не подключается к сети и подключение есть, но адрес не получен.</p>

<h2>Проверить службу и адаптер</h2>

<pre><code>systemctl status iwd

sudo iwctl
# Внутри интерактивной оболочки:
device list
station wlan0 scan
station wlan0 get-networks
station wlan0 connect "SSID"
station wlan0 show</code></pre>

<p>Команда <code>device list</code> показывает имя адаптера и состояние питания. Если адаптер выключен, включите его командой <code>device wlan0 set-property Powered on</code>. После подключения <code>station wlan0 show</code> должен показать состояние <code>connected</code> и имя сети.</p>

<h2>Ошибка <code>Network is unreachable</code></h2>

<p>Такое сообщение обычно означает, что адрес не получен и маршрута по умолчанию нет. Проверьте адрес и таблицу маршрутов:</p>

<pre><code>ip -br addr
ip route
ping -c 3 1.1.1.1
systemctl status systemd-networkd</code></pre>

<p>Если у интерфейса нет адреса вида <code>192.168.x.x</code>, значит <code>DHCP</code> не отработал. В <code>iwd</code> есть встроенный клиент, но его нужно включить. Альтернатива: <code>systemd-networkd</code> или <code>dhcpcd</code>. Два клиента на одном интерфейсе одновременно запускать не стоит.</p>

<h2>Встроенный <code>DHCP</code> в <code>iwd</code></h2>

<pre><code># /etc/iwd/main.conf
[General]
EnableNetworkConfiguration=true

sudo systemctl restart iwd</code></pre>

<p>После включения параметра <code>iwd</code> сам запрашивает адрес у сети. Если вы используете <code>NetworkManager</code>, этот параметр не нужен: он конфликтует с управлением адресами. Проверьте, что службы не включены одновременно.</p>

<h2>Журнал и частые причины</h2>

<pre><code>journalctl -u iwd -b --no-pager | tail -50
rfkill list
ip link set wlan0 up
iw reg get</code></pre>

<p>Частые причины отказа: программная блокировка <code>rfkill</code>, выключенный адаптер, неверный пароль, скрытая сеть и несовпадение типа защиты. Если сеть ранее подключалась с другим паролем, удалите профиль командой <code>known-networks "SSID" forget</code> и подключитесь заново. Для <code>WPA3</code> проверьте, что и роутер, и клиент поддерживают этот режим.</p>

<h2>Итог</h2>

<p>Сначала посмотрите <code>device list</code> и <code>station show</code>: они показывают, есть ли подключение и адрес. Если соединение установлено, но адреса нет, включите <code>EnableNetworkConfiguration</code> или поднимите отдельный клиент <code>DHCP</code>. Журнал <code>iwd</code> даёт точную причину отказа без догадок.</p>
