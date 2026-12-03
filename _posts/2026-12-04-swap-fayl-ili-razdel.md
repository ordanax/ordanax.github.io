---
layout: post
title: "Swap: swapfile или swap-раздел"
description: "Сколько подкачки нужно в 2026 году, чем файл отличается от раздела, зачем нужен zram и как проверить использование swap"
date: 2026-12-04 00:50:00 +0300
scheduled: true
permalink: /swap-fayl-ili-razdel
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - swap
  - zram
  - memory
---
<p>Подкачка нужна не только при нехватке памяти. Она помогает пережить пиковую нагрузку, ускоряет гибернацию и освобождает страницы, к которым давно не обращались. В 2026 году выбор чаще стоит между файлом подкачки, отдельным разделом и сжатием в памяти через <code>zram</code>.</p>

<h2>Посмотреть текущее состояние</h2>

<pre><code>swapon --show
free -h
cat /proc/swaps
zramctl
cat /proc/meminfo | grep -i swap</code></pre>

<p><code>swapon --show</code> перечисляет активные устройства подкачки. <code>free -h</code> показывает объём памяти и использование <code>swap</code>. <code>zramctl</code> появляется, если настроены сжатые блочные устройства. Пустой вывод <code>swapon</code> означает, что подкачка не включена.</p>

<h2>Сколько нужно</h2>

<ul>
  <li>для обычного рабочего стола хватает 4–8 ГБ;</li>
  <li>для гибернации объём не меньше объёма оперативной памяти;</li>
  <li>для сервера с большим объёмом памяти <code>swap</code> нужен скорее как страховка;</li>
  <li>при использовании <code>zram</code> отдельный раздел часто не нужен;</li>
  <li>слишком большой <code>swap</code> на быстром <code>SSD</code> сокращает его ресурс при активной записи.</li>
</ul>

<p>Старое правило «вдвое больше памяти» устарело. На машине с 32 ГБ памяти раздел на 64 ГБ почти никогда не используется. Ориентируйтесь на задачи и на возможность гибернации.</p>

<h2>Файл подкачки</h2>

<pre><code>sudo fallocate -l 8G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
swapon --show</code></pre>

<p>Файл удобен тем, что не требует переразметки. Его можно увеличить, уменьшить или удалить без изменения таблицы разделов. Для <code>Btrfs</code> и <code>XFS</code> есть ограничения: файл должен быть создан особым способом, а не простым <code>fallocate</code>.</p>

<pre><code># /etc/fstab
/swapfile none swap defaults 0 0</code></pre>

<p>Запись в <code>/etc/fstab</code> включает подкачку при загрузке. Проверьте её командой <code>swapon --show</code> после перезагрузки. Если файл лежит на зашифрованном разделе, он расшифровывается вместе с ним.</p>

<h2>Раздел подкачки</h2>

<pre><code>sudo mkswap /dev/sda3
sudo swapon /dev/sda3
# /etc/fstab
UUID=1234-5678 none swap defaults 0 0</code></pre>

<p>Раздел не зависит от файловой системы и работает на любом этапе загрузки. Его сложнее изменить: для увеличения нужна переразметка. Для гибернации раздел удобнее, потому что ядро умеет писать образ прямо в него.</p>

<h2><code>zram</code></h2>

<pre><code>sudo pacman -S zram-generator
# /etc/systemd/zram-generator.conf
[zram0]
zram-size = ram / 2
compression-algorithm = zstd

sudo systemctl daemon-reload
sudo systemctl start systemd-zram-setup@zram0.service
zramctl</code></pre>

<p><code>zram</code> создаёт сжатый блок в оперативной памяти. Обращение к нему быстрее, чем к диску, но память он всё равно занимает. Для слабых машин и ноутбуков это хороший способ сократить запись на <code>SSD</code>. Гибернация с <code>zram</code> не работает.</p>

<h2>Проверка</h2>

<pre><code>swapon --show
free -h
vmstat 1 5
cat /proc/sys/vm/swappiness</code></pre>

<p><code>swappiness</code> задаёт, насколько охотно ядро вытесняет страницы в подкачку. Значение по умолчанию подходит большинству. Понижать его до нуля не стоит: это не отключает <code>swap</code>, а лишь откладывает вытеснение.</p>

<h2>Итог</h2>

<p>Для ноутбука с <code>SSD</code> удобен файл подкачки на 4–8 ГБ. Для гибернации нужен раздел не меньше объёма памяти. Для экономии записи на диск добавьте <code>zram</code>. Проверяйте результат через <code>swapon --show</code> и <code>free -h</code>.</p>
