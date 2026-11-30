---
layout: post
title: "Смена хоста: /etc/hostname и домен в терминале"
description: "Как изменить имя компьютера, перезагрузить службу и проверить результат: /etc/hostname, /etc/hosts, hostnamectl и последствия для сети"
date: 2026-11-30 13:50:00 +0300
scheduled: true
permalink: /smena-khosta
categories:
  - linux
  - arch linux
  - system
tags:
  - arch-linux
  - hostname
  - network
  - system
---
<p>Имя хоста : это идентификатор компьютера в сети. Изменить его можно через файл <code>/etc/hostname</code> или команду <code>hostnamectl</code>. После изменения нужно перезагрузить службы и проверить, как имя отображается в журнале и при подключении по SSH.</p>

<h2>Файл hostname</h2>

<pre><code>cat /etc/hostname
sudo hostnamectl set-hostname mypc
cat /etc/hostname
reboot</code></pre>

<p>Файл содержит только одну строку с именем без домена. Изменение файла не требует перезагрузки системы, но некоторые службы могут не узнать новое имя сразу. Команда <code>hostnamectl</code> обновляет файл и связанные настройки.</p>

<h2>Файл hosts</h2>

<pre><code>cat /etc/hosts
# /etc/hosts после смены хоста
127.0.0.1 localhost
::1 localhost
192.168.1.10 mypc mypc.local</code></pre>

<p>В строке с адресом <code>127.0.0.1</code> должно быть указано имя хоста. Если оно не совпадает с тем, что в <code>/etc/hostname</code>, некоторые программы могут вести себя неожиданно. Для локального разрешения можно добавить псевдоним через точку <code>.local</code>.</p>

<h2>hostnamectl</h2>

<pre><code>hostnamectl
sudo hostnamectl set-hostname mypc
sudo hostnamectl set-hostname mypc --static
sudo hostnamectl set-hostname mypc --transient</code></pre>

<p>Команда показывает текущее имя и несколько режимов. <code>--static</code> сохраняет имя в файле, <code>--transient</code> меняет его только до перезагрузки. Для постоянного изменения используйте <code>--static</code> или прямой редактирование файла.</p>

<h2>Проверка</h2>

<pre><code>hostname
hostnamectl
ssh user@mylocal
journalctl -b | grep hostname</code></pre>

<p>Команда <code>hostname</code> показывает текущее имя. При подключении по SSH имя хоста должно совпадать с тем, что указано в <code>/etc/hosts</code>. Журнал содержит сообщения о смене имени при загрузке.</p>

<h2>Последствия</h2>

<ul>
  <li>имя хоста используется в доменных именах и при поиске сервисов;</li>
  <li>изменение хоста может потребовать обновления сертификатов;</li>
  <li>в сети может потребоваться обновление DHCP-записи;</li>
  <li>некоторые программы кешируют имя хоста и могут не обновляться;</li>
  <li>для сетевых интерфейсов лучше использовать постоянные имена, а не случайные.</li>
</ul>

<h2>Итог</h2>

<p>Используйте <code>hostnamectl set-hostname</code> для простого изменения имени. Проверьте <code>/etc/hosts</code> и перезагрузите систему, чтобы все службы узнали новое имя. Для постоянных настроек редактируйте файл напрямую.</p>
