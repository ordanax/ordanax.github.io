---
layout: post
title: "Своя точка доступа на Linux: hostapd и create_ap"
description: "Как превратить ноутбук в точку доступа Wi-Fi: проверить режим AP, настроить hostapd, dnsmasq и NAT, запустить раздачу через create_ap"
date: 2026-11-30 13:05:00 +0300
scheduled: true
permalink: /svoi-tochka-dostupa
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - wifi
  - hostapd
  - network
---
<p>Ноутбук с исправным <code>Wi-Fi</code> может раздавать сеть сам: например, когда проводной интернет есть, а роутера рядом нет. Для этого адаптер должен поддерживать режим точки доступа. Проверка занимает минуту, настройка через <code>hostapd</code> и <code>dnsmasq</code> понятна, а <code>create_ap</code> собирает всё в одну команду.</p>

<h2>Поддержка режима <code>AP</code></h2>

<pre><code>iw list | grep -A8 'Supported interface modes'
rfkill list
ip -br link</code></pre>

<p>В выводе нужен пункт <code>AP</code>. Если его нет, адаптер не сможет работать точкой доступа, и никакие настройки это не исправят. Заодно проверьте, что интерфейс не заблокирован и не занят другим менеджером сети.</p>

<h2>Освободить адаптер</h2>

<pre><code>sudo nmcli device set wlan0 managed no
sudo systemctl stop iwd
sudo ip link set wlan0 down
sudo ip link set wlan0 up</code></pre>

<p><code>NetworkManager</code> и <code>iwd</code> не должны управлять интерфейсом, который станет точкой доступа. Иначе они попытаются подключиться к чужой сети и снесут настройку. После эксперимента верните управление командой <code>nmcli device set wlan0 managed yes</code>.</p>

<h2>Настройка <code>hostapd</code></h2>

<pre><code># /etc/hostapd/hostapd.conf
interface=wlan0
driver=nl80211
ssid=MyHotspot
hw_mode=g
channel=6
ieee80211n=1
wpa=2
wpa_passphrase=длинный-пароль
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP

sudo hostapd /etc/hostapd/hostapd.conf</code></pre>

<p>Режим <code>g</code> и канал 6 относятся к диапазону 2,4 ГГц и работают почти на любом адаптере. Пароль должен быть не короче восьми символов. Строка <code>ieee80211n=1</code> включает <code>802.11n</code>. Для 5 ГГц используют <code>hw_mode=a</code> и другой канал, но не все адаптеры это поддерживают.</p>

<h2>Адреса и <code>NAT</code></h2>

<pre><code>sudo ip addr add 192.168.50.1/24 dev wlan0
sudo sysctl -w net.ipv4.ip_forward=1

sudo iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
sudo iptables -A FORWARD -i wlan0 -o eth0 -j ACCEPT
sudo iptables -A FORWARD -i eth0 -o wlan0 -m state --state RELATED,ESTABLISHED -j ACCEPT</code></pre>

<pre><code># /etc/dnsmasq.d/hotspot.conf
interface=wlan0
dhcp-range=192.168.50.10,192.168.50.100,12h
dhcp-option=3,192.168.50.1
dhcp-option=6,192.168.50.1

sudo systemctl start dnsmasq</code></pre>

<p><code>dnsmasq</code> выдаёт адреса клиентам и отвечает на их запросы имён. Правило <code>MASQUERADE</code> подменяет адрес клиента на адрес <code>eth0</code>, поэтому внешняя сеть видит только ноутбук. Имя <code>eth0</code> замените на ваш выходной интерфейс из <code>ip route</code>.</p>

<h2>Вариант через <code>create_ap</code></h2>

<pre><code>yay -S create_ap
sudo create_ap wlan0 eth0 MyHotspot длинный-пароль
sudo create_ap --list-running</code></pre>

<p><code>create_ap</code> сам поднимает <code>hostapd</code>, <code>dnsmasq</code> и правила <code>NAT</code>. Для разовой раздачи это быстрее ручной настройки. Скрипт создаёт временные файлы и убирает правила при завершении. Для постоянной точки доступа всё же удобнее службы <code>hostapd</code> и <code>dnsmasq</code>.</p>

<h2>Проверка и типичные сбои</h2>

<pre><code>iw dev wlan0 station dump
journalctl -u hostapd -b --no-pager | tail -30
ip route
ss -lunp | grep 67</code></pre>

<ul>
  <li>адаптер не поддерживает <code>AP</code> или занят другим драйвером;</li>
  <li>канал запрещён в текущем регионе;</li>
  <li><code>dnsmasq</code> уже запущен для другой сети и конфликтует;</li>
  <li>клиент не получает адрес из-за фильтра на порту 67;</li>
  <li>после перезагрузки правила <code>iptables</code> исчезли.</li>
</ul>

<h2>Итог</h2>

<p>Сначала убедитесь, что адаптер умеет режим <code>AP</code>, и освободите его от менеджера сети. Для разовой раздачи хватит <code>create_ap</code>, для постоянной настройте <code>hostapd</code>, <code>dnsmasq</code> и <code>NAT</code>. Не забудьте вернуть интерфейс под управление <code>NetworkManager</code> после эксперимента.</p>
