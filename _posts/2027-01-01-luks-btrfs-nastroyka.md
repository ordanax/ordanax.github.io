---
layout: post
title: "LUKS и Btrfs вместе: как связать шифрование и снапшоты"
description: "Как поставить Btrfs внутрь контейнера LUKS2, разнести подтома, настроить fstab и initramfs, и какие подводные камни ждут при работе."
date: 2027-01-01 00:30:00 +0300
permalink: /luks-btrfs-nastroyka
categories:
  - linux
  - arch linux
  - storage
tags:
  - luks
  - btrfs
  - encryption
  - arch-linux
---
<p>Связка <code>LUKS</code> и <code>Btrfs</code> работает надёжно: контейнер шифрует диск на блочном уровне, а файловая система внутри него даёт подтома, сжатие и снапшоты. Создают её в простом порядке: сначала шифрованный раздел, поверх него открывают устройство в <code>/dev/mapper</code>, и уже туда ставят файловую систему.</p>

<h2>Создание контейнера и файловой системы</h2>
<p>Пример ниже рассчитан на пустой раздел <code>/dev/nvme0n1p2</code>. Все команды ниже сотрут его содержимое, поэтому подставляйте своё имя устройства с особой осторожностью.</p>
<pre><code>sudo cryptsetup luksFormat --type luks2 /dev/nvme0n1p2
sudo cryptsetup open /dev/nvme0n1p2 cryptroot
sudo mkfs.btrfs -L archroot /dev/mapper/cryptroot
</code></pre>
<p>Проверить, что файловая система легла внутрь шифрования, можно через <code>lsblk -f</code>: строка <code>nvme0n1p2</code> должна показывать тип <code>crypto_LUKS</code>, а вложенное устройство <code>cryptroot</code> тип <code>btrfs</code>.</p>

<h2>Подтома для корня, дома и снапшотов</h2>
<p>Монтируем верхний уровень во временную папку и создаём подтома:</p>
<pre><code>sudo mount /dev/mapper/cryptroot /mnt
sudo btrfs subvolume create /mnt/@
sudo btrfs subvolume create /mnt/@home
sudo btrfs subvolume create /mnt/@snapshots
sudo umount /mnt

sudo mount -o subvol=/@,compress=zstd,noatime /dev/mapper/cryptroot /mnt
sudo mkdir -p /mnt/home /mnt/.snapshots
sudo mount -o subvol=/@home,compress=zstd,noatime /dev/mapper/cryptroot /mnt/home
sudo mount -o subvol=/@snapshots,noatime /dev/mapper/cryptroot /mnt/.snapshots
</code></pre>
<p>Такая схема удобна тем, что откат снапшота подтома <code>@</code> не затрагивает домашние файлы в <code>@home</code>.</p>

<h2>Автоматическое открытие при загрузке</h2>
<p>В <code>/etc/fstab</code> указывайте <code>UUID</code> внутренней файловой системы или <code>/dev/mapper/cryptroot</code> с теми же опциями <code>subvol</code>, что и при ручном монтировании. Для разблокировки до старта системы выберите один из двух путей:</p>
<ul>
  <li>классический <code>mkinitcpio</code>: хук <code>encrypt</code> в массиве <code>HOOKS</code> до <code>filesystems</code> плюс параметры <code>cryptdevice=UUID=...:cryptroot</code> и <code>root=/dev/mapper/cryptroot</code> в загрузчике;</li>
  <li>образ с хуком <code>sd-encrypt</code> и сервисом <code>initrd-root-device.target</code>: запись в <code>/etc/crypttab.initramfs</code> вида <code>cryptroot UUID=... none luks</code>.</li>
</ul>
<p>После правки конфигов выполните <code>sudo mkinitcpio -P</code> и проверьте загрузку с открытым <code>Live USB</code> под рукой.</p>

<h2>Где снапшоты не спасают</h2>
<p>Пока система загружена, контейнер уже открыт, и снапшоты <code>Btrfs</code> видны любому, кто вошёл в вашу сессию. Они защищают от случайного удаления файла и неудачного обновления, но не заменяют внешнюю резервную копию на другом диске.</p>

<h2>Нюанс с <code>TRIM</code> на <code>SSD</code></h2>
<p>Если вы решите пробрасывать команды очистки блоков сквозь шифрование опцией <code>allow-discards</code> в <code>crypttab</code>, накопитель будет быстрее поддерживать скорость записи. Плата за это в том, что по шаблону очищенных областей снаружи контейнера можно косвенно оценить объём занятых данных. На большинстве домашних систем эту опцию включают ради срока жизни диска, но решение стоит принимать осознанно.</p>
