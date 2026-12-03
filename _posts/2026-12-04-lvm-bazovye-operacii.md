---
layout: post
title: "LVM: базовые операции и расширение"
description: "Как устроен LVM, зачем нужны физические и логические тома, как создать группу, добавить диск и расширить раздел без потери данных"
date: 2026-12-04 00:30:00 +0300
scheduled: true
permalink: /lvm-bazovye-operacii
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - storage
  - lvm
  - disk
---
<p><code>LVM</code> добавляет между дисками и файловой системой слой гибкости. Раздел можно расширить, добавив новый диск, а не перестраивая таблицу разделов. Платой за это становится более сложная схема, которую нужно понимать перед установкой.</p>

<h2>Три уровня</h2>

<ul>
  <li>физический том <code>PV</code>: диск или раздел, отданный под <code>LVM</code>;</li>
  <li>группа томов <code>VG</code>: объединение физических томов в общий пул;</li>
  <li>логический том <code>LV</code>: раздел внутри группы, на нём создают файловую систему.</li>
</ul>

<p>Один диск может быть одним <code>PV</code> или несколькими разделами. Группа собирает место в единый пул, а логические тома делят его между задачами. Файловая система находится уже на <code>LV</code>, а не на диске напрямую.</p>

<h2>Посмотреть состояние</h2>

<pre><code>sudo pvs
sudo vgs
sudo lvs
lsblk
sudo pvdisplay
sudo vgdisplay
sudo lvdisplay</code></pre>

<p>Короткие команды дают сводку, длинные показывают подробности. В выводе <code>pvs</code> видно, какие устройства заняты под <code>LVM</code>. Если диск не размечен как <code>PV</code>, он не появится в списке, даже если на нём есть свободное место.</p>

<h2>Создать тома</h2>

<pre><code>sudo pvcreate /dev/sdb
sudo vgcreate vg_data /dev/sdb

sudo lvcreate -L 50G -n lv_home vg_data
sudo lvcreate -l 100%FREE -n lv_backup vg_data

sudo mkfs.ext4 /dev/vg_data/lv_home
sudo mkdir -p /home
sudo mount /dev/vg_data/lv_home /home</code></pre>

<p>Размер задаётся в гигабайтах ключом <code>-L</code> или в процентах свободного места ключом <code>-l</code>. Имя группы и тома выбирайте так, чтобы через месяц было понятно назначение. После создания тома на нём нужна файловая система, иначе смонтировать его не получится.</p>

<h2>Расширить логический том</h2>

<pre><code>sudo lvextend -L +20G /dev/vg_data/lv_home
sudo resize2fs /dev/vg_data/lv_home

# Для XFS
sudo xfs_growfs /home</code></pre>

<p>Сначала увеличивают логический том, затем файловую систему. Для <code>ext4</code> работает <code>resize2fs</code>, для <code>XFS</code>: <code>xfs_growfs</code> на смонтированном разделе. Уменьшение <code>ext4</code> возможно, но требует размонтирования, а <code>XFS</code> уменьшать нельзя.</p>

<h2>Добавить диск в группу</h2>

<pre><code>sudo pvcreate /dev/sdc
sudo vgextend vg_data /dev/sdc
sudo vgs
sudo lvextend -l +100%FREE /dev/vg_data/lv_home
sudo resize2fs /dev/vg_data/lv_home</code></pre>

<p>Новый диск становится частью пула, после чего место можно отдать любому тому. Данные при этом не переносятся: <code>LVM</code> просто начинает использовать новые блоки. Если диск откажет, потеряется только та часть данных, которая на нём лежала.</p>

<h2>Снимок для резервной копии</h2>

<pre><code>sudo lvcreate -L 5G -s -n lv_home_snap /dev/vg_data/lv_home
sudo mount /dev/vg_data/lv_home_snap /mnt/snap
sudo umount /mnt/snap
sudo lvremove /dev/vg_data/lv_home_snap</code></pre>

<p>Снимок фиксирует состояние тома на момент создания. Он занимает место только под изменения, поэтому размер снимка меньше исходного. Снимок не заменяет резервную копию: при потере диска пропадут и оригинал, и снимок.</p>

<h2>Итог</h2>

<p><code>LVM</code> удобен, когда заранее неизвестно, сколько места понадобится каждому разделу. Начните с <code>pvs</code>, <code>vgs</code> и <code>lvs</code>, чтобы увидеть текущую схему. Расширяйте том и файловую систему по шагам и проверяйте <code>df -h</code> после каждой операции.</p>
