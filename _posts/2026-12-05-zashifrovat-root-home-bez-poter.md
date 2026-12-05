---
layout: post
title: "Как зашифровать корень и /home с сохранением данных"
description: "Практический сценарий миграции на LUKS без потери файлов: резервная копия, перенос данных, настройка crypttab, fstab и загрузчика."
date: 2026-12-05 02:50:00 +0300
permalink: /zashifrovat-root-home-bez-poter
categories:
  - linux
  - arch linux
  - security
tags:
  - luks
  - encryption
  - arch-linux
  - backup
---
<p>Зашифровать уже установленную систему можно без потери файлов, но только при аккуратной миграции. Надёжный способ не в «на месте переписать раздел», а в резервной копии, создании контейнера <code>LUKS</code> и переносе данных обратно. Так у вас остаётся путь отката.</p>

<h2>Что подготовить</h2>
<ul>
  <li>внешний диск с резервной копией;</li>
  <li>живую систему на флешке (<code>Live USB</code>);</li>
  <li>запись текущих <code>UUID</code>, <code>fstab</code> и настроек загрузчика;</li>
  <li>время на проверку после переноса.</li>
</ul>
<pre><code>lsblk -f
sudo blkid
cat /etc/fstab
</code></pre>
<p>Сначала сделайте копию важных каталогов. Для домашнего раздела этого иногда достаточно, для корня лучше иметь полный образ или проверенную резервную копию.</p>

<h2>Сценарий для <code>/home</code></h2>
<p>Отдельный <code>/home</code> шифровать проще, потому что система может загрузиться без него.</p>
<pre><code># В живой системе или с размонтированным /home
sudo mkdir -p /mnt/src /mnt/dst

# Резервная копия
sudo mount /dev/sda3 /mnt/src
sudo rsync -aHAXv /mnt/src/ /mnt/backup/home/

# Создать LUKS на разделе /home
sudo umount /mnt/src
sudo cryptsetup luksFormat --type luks2 /dev/sda3
sudo cryptsetup open /dev/sda3 crypthome
sudo mkfs.ext4 -L home /dev/mapper/crypthome

# Вернуть файлы
sudo mount /dev/mapper/crypthome /mnt/dst
sudo rsync -aHAXv /mnt/backup/home/ /mnt/dst/
</code></pre>
<p>После копии добавьте запись в <code>/etc/crypttab</code> и обновите <code>/etc/fstab</code> на новый <code>UUID</code> или <code>/dev/mapper/crypthome</code>.</p>

<h2>Сценарий для корня</h2>
<p>Корневой раздел нельзя подготовить из самой работающей системы. Загружайтесь с <code>Live USB</code>.</p>
<pre><code># Пример имён устройств
# /dev/nvme0n1p1 - EFI
# /dev/nvme0n1p2 - корень

sudo mkdir -p /mnt/src /mnt/dst /mnt/backup

# Смонтировать старый корень и сделать копию
sudo mount /dev/nvme0n1p2 /mnt/src
sudo rsync -aHAXv --exclude={"/dev/*","/proc/*","/sys/*","/tmp/*","/run/*","/mnt/*","/media/*","/lost+found"} /mnt/src/ /mnt/backup/root/

# Пересоздать раздел как LUKS
sudo umount /mnt/src
sudo cryptsetup luksFormat --type luks2 /dev/nvme0n1p2
sudo cryptsetup open /dev/nvme0n1p2 cryptroot
sudo mkfs.ext4 -L root /dev/mapper/cryptroot

# Вернуть систему
sudo mount /dev/mapper/cryptroot /mnt/dst
sudo rsync -aHAXv /mnt/backup/root/ /mnt/dst/
</code></pre>
<p>Исключения для <code>/proc</code>, <code>/sys</code>, <code>/dev</code> и <code>/run</code> нужны, потому что это виртуальные каталоги, а не обычные файлы.</p>

<h2>Настройка загрузки</h2>
<p>После переноса нужно обновить <code>fstab</code>, <code>crypttab</code> и загрузочные параметры.</p>
<pre><code># Внутри новой системы (chroot)
sudo mount /dev/mapper/cryptroot /mnt
sudo mount /dev/nvme0n1p1 /mnt/boot
sudo arch-chroot /mnt
</code></pre>
<pre><code># /etc/crypttab
cryptroot  UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  none  luks
</code></pre>
<pre><code># /etc/fstab
/dev/mapper/cryptroot  /      ext4  defaults,noatime  0  1
UUID=YYYY-YYYY         /boot  vfat  umask=0077        0  2
</code></pre>
<p>Для <code>initramfs</code> в <code>Arch Linux</code> добавьте хуки <code>keyboard</code> и <code>encrypt</code> перед <code>filesystems</code> (или используйте <code>sd-encrypt</code> для <code>systemd</code>), затем пересоберите образ:</p>
<pre><code>mkinitcpio -P
bootctl update
</code></pre>
<p>В параметрах загрузчика должен быть указан источник для разблокировки, например <code>cryptdevice=UUID=...:cryptroot root=/dev/mapper/cryptroot</code> для классического хука <code>encrypt</code>.</p>

<h2>Проверка перед перезагрузкой</h2>
<ul>
  <li>проверьте <code>UUID</code> в <code>fstab</code> и <code>crypttab</code>;</li>
  <li>убедитесь, что <code>initramfs</code> собран без ошибок;</li>
  <li>проверьте, что пароль <code>LUKS</code> открывает раздел;</li>
  <li>держите <code>Live USB</code> под рукой для отката.</li>
</ul>
<pre><code>sudo cryptsetup open --test-passphrase -v /dev/nvme0n1p2
lsblk -f
</code></pre>

<h2>Итог</h2>
<p>Самый спокойный путь к шифрованию существующей системы: резервная копия, новый контейнер <code>LUKS</code>, перенос файлов и аккуратная настройка загрузки. Такой подход занимает больше времени, но сохраняет контроль над каждым шагом и снижает риск потерять доступ к системе.</p>
