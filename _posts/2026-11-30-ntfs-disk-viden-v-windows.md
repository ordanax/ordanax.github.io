---
layout: post
title: "NTFS-диск виден в Windows, но не монтируется в Linux"
description: "Почему NTFS-раздел не монтируется: ntfs3, Fast Startup, права доступа и тип файловой системы"
date: 2026-11-30 14:00:00 +0300
scheduled: true
permalink: /ntfs-disk-viden-v-windows
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - ntfs
  - storage
  - mount
---
<p>NTFS : популярная файловая система Windows. В Linux она монтируется автоматически, если <code>ntfs3</code> установлен и диск не заблокирован. Если раздел не появляется или не открывается, проблема часто связана с типом файловой системы или состоянием системы.</p>

<h2>Проверить тип раздела</h2>

<pre><code>lsblk -f
sudo fdisk -l
sudo blkid</code></pre>

<p>Команда <code>lsblk -f</code> показывает тип файловой системы для каждого раздела. Если там указано <code>ntfs</code> или <code>ntfs-3g</code>, система может использовать старый драйвер. Новый драйвер <code>ntfs3</code> установлен по умолчанию в Arch Linux.</p>

<h2>Установить ntfs3</h2>

<pre><code>sudo pacman -S ntfs3
sudo pacman -S ntfs-3g</code></pre>

<p>Драйвер <code>ntfs3</code> встроен в ядро и не требует отдельного пакета. Старый драйвер <code>ntfs-3g</code> может конфликтовать. Проверьте, что оба пакета установлены, и удалите старый, если он не нужен.</p>

<h2>Проблема Fast Startup</h2>

<pre><code>sudo pacman -S ntfs3
sudo mount -t ntfs3 /dev/sdb1 /mnt
sudo umount /mnt</code></pre>

<p>Windows включённый <code>Fast Startup</code> оставляет файловую систему в незавершённом состоянии. Это приводит к ошибкам монтирования и потере данных. Перед монтированием в Linux лучше полностью выключить Windows.</p>

<h2>Ручное монтирование</h2>

<pre><code>sudo mkdir -p /mnt/windows
sudo mount -t ntfs3 /dev/sdb1 /mnt/windows
ls -l /mnt/windows</code></pre>

<p>Для постоянного монтирования добавьте запись в <code>/etc/fstab</code>. Не используйте флаг <code>ro</code> для записи, если это не требуется. Проверьте права доступа и владение файлами после монтирования.</p>

<h2>Типичные ошибки</h2>

<ul>
  <li>раздел заблокирован системой Windows;</li>
  <li>неверный тип файловой системы или устаревший драйвер;</li>
  <li>отсутствует точка монтирования;</li>
  <li>права доступа ограничены;</li>
  <li>файловая система повреждена после некорректного отключения.</li>
</ul>

<h2>Итог</h2>

<p>Установите <code>ntfs3</code> и проверьте тип раздела через <code>lsblk -f</code>. Полностью выключите Windows перед монтированием, если используется <code>Fast Startup</code>. Для постоянного доступа добавьте запись в <code>/etc/fstab</code>.</p>
