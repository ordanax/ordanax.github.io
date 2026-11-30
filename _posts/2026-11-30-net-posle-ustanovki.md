---
layout: post
title: "Нет сети после установки Arch: частые причины"
description: "Что проверить, если после установки не работает ни Wi-Fi, ни Ethernet: интерфейс, прошивка, rfkill, служба сети и DHCP"
date: 2026-11-30 12:30:00 +0300
scheduled: true
permalink: /net-posle-ustanovki
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - network
  - install
  - troubleshooting
---
<p>В установочном образе сеть работала, а после перезагрузки в новую систему интерфейса нет или адрес не выдаётся. Причина почти всегда в том, что настройки живой среды не перенеслись в установленную систему. Ниже порядок проверки, который закрывает большинство таких случаев.</p>

<h2>Есть ли интерфейс</h2>

<pre><code>ip -br link
lspci -nnk | grep -A3 -i 'network\|ethernet'
lsusb | grep -i 'network\|wireless'
rfkill list</code></pre>

<p>Если в <code>ip link</code> нет ничего, кроме <code>lo</code>, система не увидела адаптер. Команда <code>lspci</code> покажет, распознано ли устройство и какой модуль ядра за него отвечает. Для <code>USB</code>-адаптера используйте <code>lsusb</code>. Отсутствие интерфейса тогда означает проблему драйвера или прошивки.</p>

<h2>Прошивка и модуль</h2>

<pre><code>dmesg | grep -i -E 'firmware|failed to load'
pacman -Q linux-firmware
sudo pacman -S linux-firmware
lsmod | grep -E 'iwlwifi|mt7921|rtw89|r8169'</code></pre>

<p>Сообщения о ненайденной прошивке появляются, если пакет <code>linux-firmware</code> не установлен или устарел. В <code>arch-chroot</code> проверьте, что пакет стоит именно в целевой системе, а не только в установочной среде. После установки перезагрузитесь, чтобы модуль загрузился с новыми файлами.</p>

<h2>Служба сети не включена</h2>

<pre><code>systemctl status NetworkManager
systemctl status iwd
systemctl status systemd-networkd
systemctl is-enabled NetworkManager</code></pre>

<p>Пакет может быть установлен, но служба не включена. В <code>chroot</code> выполните <code>systemctl enable NetworkManager</code> или включите <code>systemd-networkd</code>. Проверьте, что не включены два менеджера сразу: они будут мешать друг другу.</p>

<h2>Адрес и маршрут</h2>

<pre><code>ip -br addr
ip route
nmcli device status
ping -c 3 192.168.1.1</code></pre>

<p>Если интерфейс есть, но адрес начинается с <code>169.254</code>, <code>DHCP</code> не ответил. Проверьте кабель, порт роутера и состояние <code>ethtool eth0</code>. Для <code>Wi-Fi</code> убедитесь, что профиль сети создан и пароль сохранён. Пустая таблица маршрутов без адреса означает, что подключение не завершилось.</p>

<h2>Типичные ошибки после установки</h2>

<ul>
  <li>сеть настроена в установочной среде, но служба не включена в установленной системе;</li>
  <li>для <code>Wi-Fi</code> поставлен <code>iwd</code>, а профиль сети не создан;</li>
  <li>в <code>/etc/resolv.conf</code> остался адрес, которого больше нет;</li>
  <li>интерфейс переименован, а старый конфиг ссылается на прежнее имя;</li>
  <li>кабель подключён к порту, который выключен в настройках роутера.</li>
</ul>

<h2>Итог</h2>

<p>Начинайте с <code>ip link</code> и <code>rfkill</code>: они отделяют отсутствие драйвера от отсутствия настроек. Затем проверьте прошивку и включение службы. Если интерфейс появился, но адреса нет, ищите причину в <code>DHCP</code> и профиле сети, а не в ядре.</p>
