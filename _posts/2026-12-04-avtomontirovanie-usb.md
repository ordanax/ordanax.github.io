---
layout: post
title: "Автомонтирование USB и внешних дисков"
description: "Как работает автоматическое монтирование через udisks2 и gvfs, почему диск не появляется в файловом менеджере и как проверить политику монтирования"
date: 2026-12-04 00:10:00 +0300
scheduled: true
permalink: /avtomontirovanie-usb
categories:
  - linux
  - arch linux
  - storage
tags:
  - arch-linux
  - storage
  - usb
  - udisks2
---
<p>В графической системе флешка появляется в файловом менеджере сама: пользователь вставляет диск, и он открывается в <code>/run/media</code>. За это отвечают две службы: <code>udisks2</code> монтирует устройство, а <code>gvfs</code> показывает его в программах. Если автоматика не срабатывает, причина обычно в одной из них или в правах доступа.</p>

<h2>Проверить службы</h2>

<pre><code>systemctl status udisks2
ps aux | grep -E 'gvfs|udisks'
lsblk -f
journalctl -b -u udisks2 --no-pager | tail -30</code></pre>

<p><code>udisks2</code> работает как системная служба и общается с ядром. <code>gvfs</code> запускается в сессии пользователя. Если первая служба выключена, диск не смонтируется. Если вторая не работает, устройство может быть смонтировано, но не видно в файловом менеджере.</p>

<h2>Ручное монтирование для проверки</h2>

<pre><code>udisksctl status
udisksctl mount -b /dev/sdb1
udisksctl unmount -b /dev/sdb1
udisksctl info -b /dev/sdb1</code></pre>

<p>Команда <code>udisksctl mount</code> показывает, может ли служба смонтировать раздел. Если она отвечает ошибкой, смотрите журнал: там будет причина, например <code>Not authorized</code> или неподдерживаемая файловая система. Успешное монтирование создаёт точку в <code>/run/media/имя_пользователя/</code>.</p>

<h2>Права и политика</h2>

<pre><code># /etc/polkit-1/rules.d/50-udisks.rules
polkit.addRule(function(action, subject) {
    if (action.id == "org.freedesktop.udisks2.filesystem-mount" &&
        subject.isInGroup("wheel")) {
        return polkit.Result.YES;
    }
});</code></pre>

<p><code>udisks2</code> спрашивает разрешение через <code>polkit</code>. В типичной настройке участник группы <code>wheel</code> может монтировать съёмные носители. Если пользователь не входит в эту группу, запрос может быть отклонён без запроса пароля. Проверьте группы командой <code>groups</code>.</p>

<h2>Тип файловой системы</h2>

<pre><code>lsblk -f
sudo blkid /dev/sdb1
sudo pacman -S exfatprogs ntfs-3g</code></pre>

<p>Для <code>exFAT</code> нужен пакет <code>exfatprogs</code>, для <code>NTFS</code> подойдёт встроенный <code>ntfs3</code> или <code>ntfs-3g</code>. Без драйвера <code>udisks2</code> не сможет смонтировать раздел, даже если права в порядке. Проверьте, что файловая система определяется в <code>lsblk -f</code>.</p>

<h2>Если диск не появляется</h2>

<ul>
  <li>кабель или порт неисправны, проверьте <code>dmesg</code> после подключения;</li>
  <li>устройство определено как <code>USB</code>-накопитель, но раздел не создан;</li>
  <li>файловая система помечена как грязная после извлечения без размонтирования;</li>
  <li>диск зашифрован и требует разблокировки через <code>cryptsetup</code>;</li>
  <li>в системе отключена служба <code>udisks2</code> или нет <code>gvfs</code> для файлового менеджера.</li>
</ul>

<h2>Безопасное извлечение</h2>

<pre><code>udisksctl unmount -b /dev/sdb1
udisksctl power-off -b /dev/sdb
sync</code></pre>

<p>Перед извлечением размонтируйте раздел и отключите питание устройства. Команда <code>sync</code> сбрасывает кэш записи. Если выдернуть диск во время записи, файловая система может остаться в состоянии, которое потребует проверки.</p>

<h2>Итог</h2>

<p>Сначала проверьте <code>udisks2</code> и <code>gvfs</code>, затем попробуйте <code>udisksctl mount</code> вручную и посмотрите журнал. Чаще всего помогает установка драйвера файловой системы или добавление пользователя в нужную группу. Для сервера без графики автоматика не нужна: там диск монтируют через <code>/etc/fstab</code> или <code>systemd</code>.</p>
