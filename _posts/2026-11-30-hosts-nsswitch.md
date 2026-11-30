---
layout: post
title: "/etc/hosts и nsswitch.conf: порядок разрешения имён"
description: "Как работает локальный файл hosts, зачем нужен nsswitch.conf, в каком порядке система ищет имя и почему правка hosts иногда не даёт эффекта"
date: 2026-11-30 13:00:00 +0300
scheduled: true
permalink: /hosts-nsswitch
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - dns
  - network
  - hosts
---
<p>Прежде чем отправить запрос к <code>DNS</code>, система смотрит в локальные источники. Главный из них: файл <code>/etc/hosts</code>. Порядок источников задаёт <code>/etc/nsswitch.conf</code>. Если имя не находится или находится не там, проблема часто не в сервере имён, а в этих двух файлах.</p>

<h2>Формат <code>hosts</code></h2>

<pre><code>cat /etc/hosts
getent hosts example.org
getent ahosts example.org</code></pre>

<p>Каждая строка содержит адрес и одно или несколько имён. Пример:</p>

<pre><code>127.0.0.1   localhost
::1         localhost
192.168.1.10 nas nas.local
192.168.1.20 printer.lan</code></pre>

<p>Файл читается сверху вниз, побеждает первое совпадение. Комментарии начинаются с символа <code>#</code>. Записи действуют сразу, перезагрузка не нужна. Поэтому <code>hosts</code> удобен для проверки сайта до переключения <code>DNS</code> и для блокировки нежелательных доменов.</p>

<h2>Порядок в <code>nsswitch.conf</code></h2>

<pre><code>grep '^hosts' /etc/nsswitch.conf
# типичные варианты:
# hosts: files dns
# hosts: files mymachines myhostname resolve [!UNAVAIL=return] dns</code></pre>

<p>Строка <code>hosts</code> перечисляет источники слева направо. Запись <code>files dns</code> означает: сначала <code>/etc/hosts</code>, затем <code>DNS</code>. Если первым стоит <code>resolve</code>, запрос уходит в <code>systemd-resolved</code>, а тот уже решает, куда его передать. Порядок влияет и на скорость: неудачный первый источник добавляет задержку.</p>

<h2>Проверка через <code>getent</code></h2>

<pre><code>getent hosts nas
getent hosts example.org
dig +short example.org
resolvectl query example.org</code></pre>

<p><code>getent</code> использует системный порядок из <code>nsswitch.conf</code>, поэтому показывает то же, что увидит большинство программ. <code>dig</code> обращается прямо к серверу <code>DNS</code> и файл <code>hosts</code> не читает. Если <code>getent</code> и <code>dig</code> дают разные адреса, значит имя переопределено локально.</p>

<h2>Типичные ошибки</h2>

<ul>
  <li>в файле остался старый адрес после переезда сервера;</li>
  <li>одно имя встречается дважды, и побеждает первая строка;</li>
  <li>строка <code>hosts</code> в <code>nsswitch.conf</code> изменена и <code>files</code> стоит после <code>dns</code>;</li>
  <li>браузер использует собственный <code>DNS over HTTPS</code> и игнорирует системные настройки;</li>
  <li>контейнер видит свой <code>/etc/hosts</code>, а не файл хоста.</li>
</ul>

<h2>Локальные имена для домашней сети</h2>

<pre><code>sudoedit /etc/hosts
# 192.168.1.10 nas nas.local
ping -c 2 nas
ssh user@nas</code></pre>

<p>Для небольшой сети без собственного <code>DNS</code> файла <code>hosts</code> достаточно. Он не требует службы и работает даже без сети. Минус в том, что записи нужно повторять на каждой машине, а при смене адреса править везде. Для десятка устройств лучше поднять локальный <code>DNS</code>, например <code>dnsmasq</code>.</p>

<h2>Итог</h2>

<p>Сначала проверьте <code>getent hosts</code>: если имя находится, проблема не в <code>DNS</code>. Затем посмотрите строку <code>hosts</code> в <code>nsswitch.conf</code> и содержимое <code>/etc/hosts</code>. Держите файл коротким и без дублей, а для больших сетей переходите на локальный сервер имён.</p>
