---
layout: post
title: "DNS не работает: resolv.conf, systemd-resolved и stub"
description: "Как найти источник DNS, проверить resolvectl, исправить символическую ссылку resolv.conf и отличить проблему имён от проблемы соединения"
date: 2026-11-30 12:45:00 +0300
scheduled: true
permalink: /dns-resolv-conf
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - dns
  - network
  - systemd
---
<p>Если адрес <code>1.1.1.1</code> открывается, а имя сайта нет, проблема почти всегда в <code>DNS</code>. При этом файл <code>/etc/resolv.conf</code> может выглядеть правильным: его перезаписывает служба, а не человек. Ниже порядок проверки, который не ломает настройки ещё сильнее.</p>

<h2>Убедиться, что дело в именах</h2>

<pre><code>ping -c 3 1.1.1.1
ping -c 3 example.org
getent hosts example.org
resolvectl query example.org
cat /etc/resolv.conf
ls -l /etc/resolv.conf</code></pre>

<p>Команда <code>getent</code> использует системный порядок разрешения имён, а <code>resolvectl</code> обращается к <code>systemd-resolved</code>. Если <code>ping</code> по адресу работает, а по имени нет, маршрут и соединение в порядке. Дальше нужно понять, какой сервер прописан и кто им управляет.</p>

<h2>Кто управляет файлом</h2>

<pre><code>systemctl status systemd-resolved
resolvectl status
readlink -f /etc/resolv.conf
nmcli device show | grep -i dns</code></pre>

<p>При включённом <code>systemd-resolved</code> файл обычно указывает на на <code>/run/systemd/resolve/stub-resolv.conf</code>, а внутри указан адрес <code>127.0.0.53</code>. Это не ошибка: запросы идут к локальной службе, которая передаёт их дальше. Если файл обычный и содержит старый адрес, его может перезаписать <code>NetworkManager</code> при следующем подключении.</p>

<h2>Исправить через <code>systemd-resolved</code></h2>

<pre><code>sudo systemctl enable --now systemd-resolved
sudo ln -sf /run/systemd/resolve/stub-resolv.conf /etc/resolv.conf
resolvectl flush-caches
resolvectl query example.org</code></pre>

<p>Символическая ссылка связывает системный файл с локальным ответчиком. Кэш очищают после смены серверов или правки маршрутов. Если <code>resolvectl</code> отвечает, а обычные программы нет, проверьте строку <code>hosts</code> в <code>/etc/nsswitch.conf</code>: там должен быть источник <code>resolve</code> или <code>dns</code>.</p>

<h2>Настроить серверы через <code>NetworkManager</code></h2>

<pre><code>nmcli connection modify "Wired connection 1" ipv4.dns "1.1.1.1,8.8.8.8"
nmcli connection modify "Wired connection 1" ipv4.ignore-auto-dns yes
nmcli connection up "Wired connection 1"
resolvectl status | grep -A2 'DNS Servers'</code></pre>

<p>Параметр <code>ignore-auto-dns</code> запрещает брать серверы из <code>DHCP</code>. Без него провайдерский адрес может вернуться после переподключения. Для <code>VPN</code> проверьте, не тянет ли туннель собственные серверы и не остаются ли они после отключения.</p>

<h2>Частые причины</h2>

<ul>
  <li><code>resolv.conf</code> перезаписан службой, а правка сделана вручную;</li>
  <li>после <code>VPN</code> остался недоступный сервер имён;</li>
  <li>локальный <code>dnsmasq</code> или контейнер занял порт 53;</li>
  <li>межсетевой экран блокирует <code>UDP</code> на порту 53;</li>
  <li>прописан только <code>IPv6</code>-сервер, а сеть его не поддерживает.</li>
</ul>

<h2>Итог</h2>

<p>Сначала проверьте адрес и имя отдельно, затем посмотрите <code>resolvectl status</code> и тип файла <code>resolv.conf</code>. Не редактируйте файл, которым управляет служба: меняйте настройки в <code>NetworkManager</code> или <code>systemd-resolved</code>. Если внешний сервер отвечает через <code>dig</code>, а локальный нет, ищите конфликт на порту 53.</p>
