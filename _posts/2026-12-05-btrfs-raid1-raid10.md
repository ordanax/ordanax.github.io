---
layout: post
title: "Btrfs RAID1 и RAID10: как собрать и что учитывать"
description: "Как устроены профили RAID1 и RAID10 в Btrfs, какие команды нужны для создания массива, замены диска и проверки состояния"
date: 2026-12-05 00:40:00 +0300
scheduled: true
permalink: /btrfs-raid1-raid10
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - btrfs
  - raid
  - storage
---
<p><code>Btrfs</code> умеет собирать массив прямо на уровне файловой системы. Для домашних серверов обычно рассматривают <code>RAID1</code> и <code>RAID10</code>: первый хранит две копии данных, второй сочетает зеркалирование и распределение по дискам. Перед сборкой стоит помнить, что это не замена резервной копии.</p>

<h2>Что означают профили</h2>

<ul>
  <li><code>RAID1</code>: две копии каждого блока на разных устройствах;</li>
  <li><code>RAID10</code>: зеркала плюс чередование, минимум четыре диска;</li>
  <li><code>single</code>: без дублирования, максимум объёма;</li>
  <li><code>dup</code>: две копии на одном устройстве, только от отдельных ошибок.</li>
</ul>

<p>В <code>Btrfs</code> профиль данных и профиль метаданных задаются отдельно. Для надёжности обычно ставят одинаковый профиль для данных и метаданных, например <code>-d raid1 -m raid1</code>.</p>

<h2>Создание массива</h2>

<pre><code>sudo mkfs.btrfs -L data -d raid1 -m raid1 /dev/sdb /dev/sdc
sudo mkdir -p /mnt/data
sudo mount /dev/sdb /mnt/data
sudo btrfs filesystem show /mnt/data
sudo btrfs filesystem df /mnt/data</code></pre>

<p>Для <code>RAID10</code> нужно минимум четыре устройства. Монтировать можно любое устройство из массива: <code>Btrfs</code> сама соберёт пул. После создания проверьте, что оба профиля действительно выбраны как ожидалось.</p>

<h2>Проверка состояния</h2>

<pre><code>sudo btrfs device stats /mnt/data
sudo btrfs scrub start -Bd /mnt/data
sudo btrfs filesystem usage /mnt/data
dmesg | grep -i btrfs</code></pre>

<p><code>device stats</code> показывает ошибки чтения, записи и повреждения контрольных сумм по каждому устройству. <code>scrub</code> читает данные и проверяет контрольные суммы. Для зеркала ошибки чтения можно исправить из второй копии, если она цела.</p>

<h2>Замена диска</h2>

<pre><code>sudo btrfs replace start /dev/sdb /dev/sdd /mnt/data
sudo btrfs replace status /mnt/data
sudo btrfs filesystem show /mnt/data</code></pre>

<p>Команда <code>replace</code> копирует данные на новый диск на месте. Если диск уже исчез, используется процедура с <code>btrfs device remove missing</code> и добавлением нового устройства. Перед заменой убедитесь, что оставшиеся диски здоровы.</p>

<h2>Балансировка</h2>

<pre><code>sudo btrfs balance start -dusage=50 -musage=50 /mnt/data
sudo btrfs balance status /mnt/data
sudo btrfs balance cancel /mnt/data</code></pre>

<p>Балансировка перераспределяет блоки между устройствами. Полный баланс на большом массиве может идти долго и создавать нагрузку. Для обычного обслуживания достаточно ограничить его по проценту использования блоков.</p>

<h2>Ограничения и риски</h2>

<ul>
  <li><code>RAID1</code> в <code>Btrfs</code> означает две копии, даже если устройств больше двух;</li>
  <li>массив не защищает от удаления файлов, шифровальщика или пожара;</li>
  <li>разные размеры дисков используются не так очевидно, как в обычном <code>RAID</code>;</li>
  <li>перед обновлением ядра полезно иметь проверенную резервную копию;</li>
  <li>мониторинг <code>scrub</code> и <code>device stats</code> нужно запускать регулярно.</li>
</ul>

<h2>Итог</h2>

<p><code>RAID1</code> в <code>Btrfs</code> подходит для простой зеркальной схемы на двух дисках, <code>RAID10</code> для четырёх и более. После сборки проверяйте профиль, запускайте <code>scrub</code> и следите за статистикой устройств. Зеркало снижает риск отказа диска, но не отменяет резервное копирование.</p>
