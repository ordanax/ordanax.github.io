---
layout: post
title: "Проброс портов и NAT: iptables и nftables"
description: "Как включить переадресацию, открыть порт наружу и вернуть ответный трафик: правила DNAT, MASQUERADE и их аналоги в nftables"
date: 2026-11-30 13:10:00 +0300
scheduled: true
permalink: /probros-portov-nat
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - network
  - iptables
  - nftables
---
<p>Проброс порта нужен, когда служба работает на внутренней машине, а обращаться к ней хотят снаружи. Маршрутизатор подменяет адрес назначения и возвращает ответы обратно. В <code>Linux</code> это делается через <code>iptables</code> или <code>nftables</code>, и без включённой переадресации пакеты просто не пройдут между интерфейсами.</p>

<h2>Включить переадресацию</h2>

<pre><code>sysctl net.ipv4.ip_forward
sudo sysctl -w net.ipv4.ip_forward=1
echo 'net.ipv4.ip_forward = 1' | sudo tee /etc/sysctl.d/99-forward.conf
sudo sysctl --system</code></pre>

<p>Без этой настройки ядро отбросит пакеты, которые пришли на один интерфейс, а уходят через другой. Для <code>IPv6</code> отдельно включают <code>net.ipv6.conf.all.forwarding</code>. Проверка после правки: значение должно быть <code>1</code>, а не <code>0</code>.</p>

<h2>Проброс через <code>iptables</code></h2>

<pre><code># Внешний адрес 203.0.113.5, внутренний сервер 192.168.1.10:80
sudo iptables -t nat -A PREROUTING -i eth0 -p tcp --dport 8080 \
  -j DNAT --to-destination 192.168.1.10:80

sudo iptables -A FORWARD -i eth0 -o eth1 -p tcp -d 192.168.1.10 \
  --dport 80 -m state --state NEW,ESTABLISHED,RELATED -j ACCEPT
sudo iptables -A FORWARD -i eth1 -o eth0 -m state --state ESTABLISHED,RELATED -j ACCEPT</code></pre>

<p>Правило <code>DNAT</code> меняет адрес назначения, а правила <code>FORWARD</code> разрешают пакету пройти дальше. Внешний порт <code>8080</code> может отличаться от внутреннего <code>80</code>. Если цепочка <code>FORWARD</code> имеет политику <code>DROP</code>, без явного разрешения пакет не пройдёт даже при верном <code>DNAT</code>.</p>

<h2>Тот же результат в <code>nftables</code></h2>

<pre><code>sudo nft add table ip nat
sudo nft 'add chain ip nat prerouting { type nat hook prerouting priority dstnat; }'
sudo nft 'add chain ip nat postrouting { type nat hook postrouting priority srcnat; }'

sudo nft add rule ip nat prerouting iif eth0 tcp dport 8080 \
  dnat to 192.168.1.10:80
sudo nft add rule ip nat postrouting oif eth0 masquerade

sudo nft add table inet filter
sudo nft 'add chain inet filter forward { type filter hook forward priority filter; policy drop; }'
sudo nft add rule inet filter forward ct state established,related accept
sudo nft add rule inet filter forward iif eth0 oif eth1 ip daddr 192.168.1.10 tcp dport 80 accept</code></pre>

<p>В <code>nftables</code> таблицы и цепочки создаются явно. Правила действуют до перезагрузки, если не сохранены в файл. Для постоянной конфигурации пишут <code>/etc/nftables.conf</code> и включают службу <code>nftables</code>.</p>

<h2>Проверка и сохранение</h2>

<pre><code>sudo iptables -t nat -L PREROUTING -n -v
sudo nft list ruleset
sudo conntrack -L | grep 8080
curl -s -o /dev/null -w '%{http_code}\n' http://203.0.113.5:8080
sudo iptables-save | sudo tee /etc/iptables/iptables.rules</code></pre>

<p>Счётчики пакетов показывают, дошло ли правило до дела. <code>conntrack</code> видит установленное соединение и помогает отличить проблему фильтра от проблемы службы. Проверять проброс лучше с внешней сети: изнутри адрес может не открываться из-за особенностей <code>NAT</code>.</p>

<h2>Частые ошибки</h2>

<ul>
  <li>переадресация выключена, и пакеты не уходят между интерфейсами;</li>
  <li>правило добавлено в <code>OUTPUT</code> вместо <code>PREROUTING</code>;</li>
  <li>порт открыт в <code>nat</code>, но закрыт в <code>FORWARD</code>;</li>
  <li>служба слушает только <code>127.0.0.1</code> и недоступна из сети;</li>
  <li>правила не сохранены и пропали после перезагрузки;</li>
  <li>провайдер блокирует входящие соединения на этот порт.</li>
</ul>

<h2>Итог</h2>

<p>Включите <code>ip_forward</code>, добавьте <code>DNAT</code> и разрешающий <code>FORWARD</code>, затем проверьте счётчики и соединение снаружи. Не открывайте наружу лишние службы и ограничьте источник адресов, если доступ нужен только вам. После настройки сохраните правила, иначе после перезагрузки всё вернётся в исходное состояние.</p>
