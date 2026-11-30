---
layout: post
title: "Статический IP: NetworkManager и systemd-networkd"
description: "Как задать постоянный адрес, шлюз и DNS через nmcli и файл network, проверить маршрут и не потерять доступ к удалённому серверу"
date: 2026-11-30 12:20:00 +0300
scheduled: true
permalink: /staticheskiy-ip
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - network
  - ip
  - systemd
---
<p>Постоянный адрес нужен серверу, принтеру и любому устройству, к которому обращаются по <code>IP</code>. В домашней сети проще закрепить адрес на роутере, но если такой возможности нет, его задают на самой машине. Ниже два способа: через <code>NetworkManager</code> и через <code>systemd-networkd</code>.</p>

<h2><code>NetworkManager</code></h2>

<pre><code>nmcli connection show

sudo nmcli connection modify "Wired connection 1" \
  ipv4.method manual \
  ipv4.addresses 192.168.1.50/24 \
  ipv4.gateway 192.168.1.1 \
  ipv4.dns "1.1.1.1,8.8.8.8"

sudo nmcli connection up "Wired connection 1"
ip -br addr
ip route</code></pre>

<p>Имя профиля возьмите из первой команды, оно может отличаться от примера. Метод <code>manual</code> отключает <code>DHCP</code> и использует указанные адреса. Маска задаётся вместе с адресом через косую черту, а несколько <code>DNS</code> перечисляются через запятую в кавычках.</p>

<h2><code>systemd-networkd</code></h2>

<pre><code># /etc/systemd/network/20-wired.network
[Match]
Name=enp3s0

[Network]
Address=192.168.1.50/24
Gateway=192.168.1.1
DNS=1.1.1.1
DNS=8.8.8.8</code></pre>

<pre><code>sudo systemctl restart systemd-networkd
networkctl status enp3s0
ip -br addr</code></pre>

<p>Имя интерфейса проверьте командой <code>ip -br link</code>: в примере указано <code>enp3s0</code>, у вас может быть другое. Файл должен лежать в каталоге <code>/etc/systemd/network</code> и иметь расширение <code>.network</code>. После правки достаточно <code>networkctl reload</code> и <code>networkctl reconfigure enp3s0</code>.</p>

<h2>Проверка</h2>

<pre><code>ping -c 3 192.168.1.1
ping -c 3 1.1.1.1
resolvectl query example.org
ip route get 1.1.1.1</code></pre>

<p>Сначала проверяется шлюз, затем внешний адрес, потом <code>DNS</code>. Если шлюз отвечает, а внешний адрес нет, смотрите маршрут по умолчанию. Если адреса открываются, но имена нет, проблема в <code>DNS</code>, а не в самом подключении.</p>

<h2>Возврат к <code>DHCP</code></h2>

<pre><code>sudo nmcli connection modify "Wired connection 1" ipv4.method auto
sudo nmcli connection up "Wired connection 1"

# Для systemd-networkd изменить файл:
# [Network]
# DHCP=yes</code></pre>

<p>Перед сменой адреса на удалённом сервере держите открытой вторую сессию <code>ssh</code> и по возможности имейте доступ через консоль. Если новый адрес окажется недоступен, старая сессия позволит вернуть настройки. Для временной проверки можно запланировать возврат командой <code>systemd-run</code>.</p>

<h2>Итог</h2>

<p>В графической системе удобнее <code>nmcli</code>, на сервере хватает файла <code>.network</code>. Главное, не запускать два менеджера одновременно и проверять не только адрес, но и шлюз с <code>DNS</code>. Тогда статическая настройка не превратится в потерю связи.</p>
