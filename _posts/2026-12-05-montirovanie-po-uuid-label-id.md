---
layout: post
title: "Монтирование по UUID, LABEL и ID: что выбрать"
description: "Чем отличаются способы указать раздел в fstab и systemd: UUID, метка, путь по ID, плюсы и минусы каждого варианта"
date: 2026-12-05 00:10:00 +0300
scheduled: true
permalink: /montirovanie-po-uuid-label-id
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - storage
  - fstab
  - uuid
---
<p>Имя устройства вроде <code>/dev/sdb1</code> может измениться после подключения нового диска или перестановки кабеля. Для постоянного монтирования лучше использовать идентификатор, который принадлежит самому разделу. В <code>Linux</code> есть несколько таких способов, и у каждого есть свои ограничения.</p>

<h2>Где взять идентификаторы</h2>

<pre><code>lsblk -f
blkid
ls -l /dev/disk/by-uuid/
ls -l /dev/disk/by-label/
ls -l /dev/disk/by-id/</code></pre>

<p><code>lsblk -f</code> показывает имя, тип файловой системы, метку и <code>UUID</code> в одной таблице. Каталоги <code>/dev/disk/by-*</code> содержат символические ссылки на реальные устройства. Эти ссылки создаёт <code>udev</code> при загрузке и при подключении диска.</p>

<h2><code>UUID</code></h2>

<pre><code># /etc/fstab
UUID=8f2a1c4d-9b6e-4f1a-a2d3-1c9e7b5a6d4f  /home  ext4  defaults  0  2</code></pre>

<p><code>UUID</code> создаётся при форматировании и обычно уникален. Это самый распространённый вариант для <code>/etc/fstab</code>. Минус в том, что длинная строка плохо читается и её легко перепутать при ручном вводе. Копируйте значение через <code>blkid</code>, а не набирайте с экрана.</p>

<h2><code>LABEL</code></h2>

<pre><code>sudo e2label /dev/sda2 data
sudo fatlabel /dev/sda1 EFI

# /etc/fstab
LABEL=data  /mnt/data  ext4  defaults  0  2</code></pre>

<p>Метка читается человеком и удобна для флешек и резервных дисков. Проблема начинается, когда две флешки получают одинаковую метку: система не гарантирует, какой раздел будет выбран. Для внутренних дисков сервера лучше не полагаться на метку без проверки уникальности.</p>

<h2>Путь по <code>ID</code></h2>

<pre><code>ls -l /dev/disk/by-id/
/dev/disk/by-id/ata-Samsung_SSD_860_EVO_1TB_S3Z9NB0K123456X-part2</code></pre>

<p>Идентификатор по <code>ID</code> привязан к модели и серийному номеру устройства. Он полезен, когда нужно отличить два одинаковых диска или привязать правило к конкретному накопителю. Для разделов добавляется суффикс <code>-part</code>, для целого диска ссылки нет.</p>

<h2><code>PARTUUID</code> и <code>PARTLABEL</code></h2>

<pre><code>lsblk -o NAME,PARTUUID,PARTLABEL
# /etc/fstab
PARTUUID=3c1b2a9d-01  none  swap  defaults  0  0</code></pre>

<p><code>PARTUUID</code> и <code>PARTLABEL</code> относятся к записи в таблице разделов <code>GPT</code> или <code>MBR</code>, а не к файловой системе. Они сохраняются даже после форматирования раздела. Это удобно для загрузчика и подкачки, но после пересоздания таблицы разделов значения изменятся.</p>

<h2>Что выбрать</h2>

<ul>
  <li>системные разделы в <code>fstab</code>: <code>UUID</code>;</li>
  <li>съёмные носители с понятным именем: <code>LABEL</code>;</li>
  <li>привязка к конкретному физическому диску: <code>/dev/disk/by-id/</code>;</li>
  <li>загрузочные и служебные записи <code>GPT</code>: <code>PARTUUID</code>;</li>
  <li>временные эксперименты: имя устройства, но не для постоянной записи.</li>
</ul>

<h2>Проверка</h2>

<pre><code>sudo findmnt --verify
sudo mount -a
lsblk -f</code></pre>

<p>Команда <code>findmnt --verify</code> проверяет записи <code>/etc/fstab</code> без реального монтирования. <code>mount -a</code> пробует применить все записи сразу. Запускайте проверку до перезагрузки, иначе ошибка в <code>fstab</code> может остановить загрузку.</p>

<h2>Итог</h2>

<p>Для большинства систем выбирайте <code>UUID</code>: он устойчив к смене имени устройства и понятен всем инструментам. Метки оставьте для носителей, которые вы часто переносите между машинами. Перед перезагрузкой проверяйте <code>fstab</code> командой <code>findmnt --verify</code>.</p>
