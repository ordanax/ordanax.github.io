---
layout: post
title: "Монтирование образов ISO и IMG в Linux"
description: "Как подключить ISO или IMG через loop, посмотреть разделы внутри образа и безопасно отключить его после работы"
date: 2026-12-05 02:00:00 +0300
scheduled: true
permalink: /mount-iso-img
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - storage
  - iso
  - mount
---
<p>Образ диска можно подключить как обычное устройство. Это удобно для проверки установочного <code>ISO</code>, извлечения файлов из резервной копии или просмотра содержимого образа диска без записи на флешку. В <code>Linux</code> за это отвечает механизм <code>loop</code>.</p>

<h2>Подключить <code>ISO</code></h2>

<pre><code>mkdir -p ~/mnt/iso
sudo mount -o loop,ro ~/Downloads/image.iso ~/mnt/iso
ls ~/mnt/iso
findmnt ~/mnt/iso</code></pre>

<p>Параметр <code>loop</code> создаёт блочное устройство из файла. Опция <code>ro</code> монтирует образ только для чтения, это безопасный режим по умолчанию. После работы каталог можно просто отмонтировать.</p>

<h2>Отключить образ</h2>

<pre><code>sudo umount ~/mnt/iso
# Если образ был подключён через losetup
sudo losetup -a
sudo losetup -d /dev/loop0</code></pre>

<p>Если <code>umount</code> пишет, что устройство занято, проверьте, не открыт ли каталог в терминале или файловом менеджере. Команда <code>losetup -a</code> показывает все активные петлевые устройства.</p>

<h2>Образ диска с разделами</h2>

<pre><code>sudo losetup -fP --show disk.img
lsblk /dev/loop0
sudo mount -o ro /dev/loop0p1 /mnt/img
</code></pre>

<p>Ключ <code>-P</code> заставляет ядро прочитать таблицу разделов внутри образа. Так появляются устройства вида <code>loop0p1</code>, <code>loop0p2</code>. Это подходит для образов, снятых с целого диска.</p>

<h2>Создать и подключить <code>IMG</code></h2>

<pre><code>dd if=/dev/zero of=test.img bs=1M count=100
mkfs.ext4 test.img
mkdir -p ~/mnt/img
sudo mount -o loop test.img ~/mnt/img
</code></pre>

<p>Обычный файл с файловой системой тоже можно монтировать через <code>loop</code>. Такой приём полезен для тестов и изолированных контейнеров. Не забывайте, что размер файла ограничивает доступное место внутри образа.</p>

<h2>Просмотр содержимого без монтирования</h2>

<pre><code>bsdtar -tf image.iso | head
7z l image.iso | head
isoinfo -d -i image.iso</code></pre>

<p>Если нужно только посмотреть или извлечь несколько файлов, полное монтирование не обязательно. Архиваторы и <code>isoinfo</code> часто справляются быстрее. Это удобно, когда у вас нет прав <code>sudo</code> на монтирование.</p>

<h2>Частые проблемы</h2>

<ul>
  <li>ошибка <code>wrong fs type</code> при попытке монтировать образ диска без <code>-P</code>;</li>
  <li>занятый каталог не даёт выполнить <code>umount</code>;</li>
  <li>образ <code>ISO</code> с гибридной структурой открывается по-разному в разных инструментах;</li>
  <li>нехватка места в <code>/tmp</code> не связана с <code>loop</code>, но мешает распаковке;</li>
  <li>монтирование без <code>ro</code> может случайно изменить образ.</li>
</ul>

<h2>Итог</h2>

<p>Для <code>ISO</code> обычно хватает <code>mount -o loop,ro</code>. Для образа целого диска используйте <code>losetup -fP</code>, чтобы получить разделы. После работы отключайте устройство и проверяйте, что петлевых монтирований не осталось.</p>
