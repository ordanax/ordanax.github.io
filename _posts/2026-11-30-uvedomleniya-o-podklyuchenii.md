---
layout: post
title: "Уведомления о подключении: хуки NetworkManager"
description: "Как запускать скрипт при подключении и отключении сети через dispatcher, получать события nmcli monitor и не устраивать шторм уведомлений"
date: 2026-11-30 13:15:00 +0300
scheduled: true
permalink: /uvedomleniya-o-podklyuchenii
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - networkmanager
  - network
  - scripts
---
<p>Иногда нужно не просто подключиться к сети, а узнать об этом: перезапустить синхронизацию, сменить профиль <code>VPN</code>, показать уведомление или записать событие в журнал. <code>NetworkManager</code> даёт для этого <code>dispatcher</code>: каталог скриптов, которые вызываются при смене состояния интерфейса.</p>

<h2>События <code>dispatcher</code></h2>

<pre><code>ls /etc/NetworkManager/dispatcher.d/
man NetworkManager-dispatcher
journalctl -u NetworkManager-dispatcher -b --no-pager | tail -30</code></pre>

<p>Скрипт получает два аргумента: имя интерфейса и событие. Основные события: <code>up</code>, <code>down</code>, <code>vpn-up</code>, <code>vpn-down</code>, <code>hostname</code> и <code>dhcp4-change</code>. Файл должен быть исполняемым и принадлежать пользователю <code>root</code>. <code>NetworkManager</code> игнорирует скрипты с неверными правами.</p>

<h2>Скрипт с уведомлением</h2>

<pre><code>sudo tee /etc/NetworkManager/dispatcher.d/50-notify &gt;/dev/null &lt;&lt;'EOF'
#!/bin/sh
IFACE="$1"
ACTION="$2"
LOG=/var/log/nm-events.log

echo "$(date '+%F %T') $IFACE $ACTION" &gt;&gt; "$LOG"

if [ "$ACTION" = "up" ]; then
    logger -t nm-event "connected: $IFACE"
fi
exit 0
EOF

sudo chmod 755 /etc/NetworkManager/dispatcher.d/50-notify
sudo chown root:root /etc/NetworkManager/dispatcher.d/50-notify</code></pre>

<p>Скрипт запускается от <code>root</code> и не имеет доступа к графической сессии. Команда <code>notify-send</code> из него не сработает без указания дисплея и файла авторизации. Для всплывающих сообщений лучше писать в журнал, а показ поручить отдельной службе пользователя.</p>

<h2>Уведомление в сессии пользователя</h2>

<pre><code># ~/.config/systemd/user/nm-notify.service
[Unit]
Description=Watch NetworkManager events

[Service]
ExecStart=/usr/bin/nmcli monitor
Restart=always

[Install]
WantedBy=default.target</code></pre>

<pre><code>nmcli monitor
nmcli -t -f STATE general
nmcli device status</code></pre>

<p><code>nmcli monitor</code> печатает изменения состояния в реальном времени. Его удобно запустить в отдельном терминале или обернуть скриптом, который вызывает <code>notify-send</code> от имени пользователя. Такой подход не требует прав <code>root</code> и работает в графической сессии.</p>

<h2>Фильтр по интерфейсу и типу</h2>

<pre><code>#!/bin/sh
IFACE="$1"
ACTION="$2"

case "$IFACE" in
    wlan0|enp3s0) ;;
    *) exit 0 ;;
esac

[ "$ACTION" = "up" ] || exit 0
logger -t nm-event "network ready on $IFACE"
</code></pre>

<p>Без фильтра скрипт срабатывает на каждый виртуальный интерфейс, туннель и мост. Это создаёт лишние запуски и мешает читать журнал. Проверяйте имя интерфейса и событие в начале скрипта, а тяжёлые операции запускайте в фоне, чтобы не задерживать <code>NetworkManager</code>.</p>

<h2>Другие менеджеры</h2>

<ul>
  <li><code>systemd-networkd</code>: события ловит <code>networkd-dispatcher</code> с каталогами по типу события;</li>
  <li><code>iwd</code>: подписка на сигналы через <code>busctl monitor</code> или <code>iw event</code>;</li>
  <li><code>nm-applet</code> и <code>plasma-nm</code>: показывают свои уведомления, если включить их в настройках;</li>
  <li><code>dhcpcd</code>: выполняет хуки из каталога <code>/etc/dhcpcd.exit-hooks.d</code>.</li>
</ul>

<h2>Итог</h2>

<p>Для системных действий используйте <code>dispatcher</code> и пишите в журнал, а для сообщений пользователю берите <code>nmcli monitor</code> в его сессии. Фильтруйте события по интерфейсу и не выполняйте долгих операций синхронно. Тогда уведомления не превратятся в шторм при каждом переподключении.</p>
