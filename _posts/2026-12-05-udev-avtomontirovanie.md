---
layout: post
title: "Автомонтирование по правилам udev"
description: "Как настроить правило udev для флешки или внешнего диска: стабильное имя, запуск монтирования через systemd и безопасные ограничения"
date: 2026-12-05 01:20:00 +0300
scheduled: true
permalink: /udev-avtomontirovanie
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - udev
  - storage
  - automount
---
<p>Когда нужно стабильно подключать один и тот же внешний диск, одного <code>UUID</code> в <code>fstab</code> иногда мало. Правила <code>udev</code> позволяют назначить устройству понятное имя и запустить монтирование в нужный момент. Этот способ подходит для стационарных сценариев, где важна предсказуемость.</p>

<h2>Когда правило уместно</h2>

<ul>
  <li>резервный диск всегда подключается к одному порту;</li>
  <li>нужна стабильная ссылка вроде <code>/dev/backup-disk</code>;</li>
  <li>требуется запуск скрипта после появления устройства;</li>
  <li>автоматика рабочего стола не подходит на сервере.</li>
</ul>

<p>Для обычной флешки проще использовать <code>udisks2</code> или запись в <code>fstab</code> с <code>nofail</code>. <code>udev</code> полезен там, где нужна точная реакция на конкретное устройство.</p>

<h2>Собрать сведения об устройстве</h2>

<pre><code>lsblk -o NAME,SIZE,MODEL,SERIAL,UUID
udevadm info --query=all --name=/dev/sdb
udevadm info --query=all --attribute-walk --name=/dev/sdb1</code></pre>

<p>Для правила нужны устойчивые атрибуты: серийный номер, модель, <code>UUID</code> файловой системы. Не привязывайтесь к имени <code>/dev/sdb</code>, потому что оно зависит от порядка подключения.</p>

<h2>Правило для символической ссылки</h2>

<pre><code># /etc/udev/rules.d/90-backup-disk.rules
SUBSYSTEM=="block", ENV{ID_FS_UUID}=="8f2a1c4d-9b6e-4f1a-a2d3-1c9e7b5a6d4f", SYMLINK+="backup-disk"</code></pre>

<pre><code>sudo udevadm control --reload-rules
sudo udevadm trigger
ls -l /dev/backup-disk</code></pre>

<p>После перезагрузки правил <code>udev</code> создаст ссылку на нужный раздел. Эту ссылку удобно использовать в скриптах и в <code>fstab</code>. Проверяйте правило на тестовом устройстве, чтобы не затронуть системный диск.</p>

<h2>Монтирование через <code>systemd</code></h2>

<pre><code># /etc/systemd/system/mnt-backup.mount
[Unit]
Description=Mount backup disk

[Mount]
What=/dev/backup-disk
Where=/mnt/backup
Type=ext4
Options=defaults,noatime

[Install]
WantedBy=multi-user.target</code></pre>

<pre><code>sudo systemctl daemon-reload
sudo systemctl enable --now mnt-backup.mount
systemctl status mnt-backup.mount</code></pre>

<p>Служба монтирования в <code>systemd</code> понятнее, чем длинный скрипт прямо в правиле <code>udev</code>. Само правило должно оставаться простым: определить устройство и создать предсказуемое имя.</p>

<h2>Чего избегать</h2>

<ul>
  <li>не запускайте долгие задачи прямо из правила <code>udev</code>;</li>
  <li>не делайте <code>mount</code> сложной цепочкой в одной строке;</li>
  <li>не опирайтесь на <code>/dev/sdX</code>;</li>
  <li>не забывайте про <code>nofail</code> для съёмных носителей;</li>
  <li>не тестируйте новое правило на диске с единственной копией данных.</li>
</ul>

<h2>Проверка</h2>

<pre><code>sudo udevadm test /sys/class/block/sdb1
journalctl -u mnt-backup.mount -b --no-pager
findmnt /mnt/backup</code></pre>

<p><code>udevadm test</code> показывает, как правило применяется к устройству. Журнал службы монтирования поможет понять, почему диск не появился в каталоге. Если правило не сработало, проверьте точность атрибутов.</p>

<h2>Итог</h2>

<p>Правила <code>udev</code> хороши для стабильного имени и предсказуемой реакции на конкретный диск. Для самого монтирования лучше использовать <code>systemd</code> или <code>fstab</code>. Держите правило коротким, а идентификацию привязывайте к <code>UUID</code> или серийному номеру.</p>
