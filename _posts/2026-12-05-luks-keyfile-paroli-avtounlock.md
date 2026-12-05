---
layout: post
title: "LUKS: ключевые файлы, смена паролей и автоматическая разблокировка"
description: "Как управлять слотами ключей LUKS: добавить и удалить пароль, использовать keyfile, настроить автоматическое открытие раздела."
date: 2026-12-05 02:40:00 +0300
permalink: /luks-keyfile-paroli-avtounlock
categories:
  - linux
  - arch linux
  - security
tags:
  - luks
  - encryption
  - systemd
  - arch-linux
---
<p>У контейнера <code>LUKS</code> есть слоты ключей. В разные слоты можно записать несколько парольных фраз или ключевых файлов. Это удобно для резервного доступа, ротации пароля и автоматического открытия дополнительного раздела при загрузке.</p>

<h2>Посмотреть занятые слоты</h2>
<pre><code># Общая информация по заголовку
sudo cryptsetup luksDump /dev/sda2

# Проверить, какой слот подходит к фразе
sudo cryptsetup open --test-passphrase -v /dev/sda2
</code></pre>
<p>Команда с <code>--test-passphrase</code> показывает номер слота, который подошёл. Перед удалением старой фразы полезно убедиться, что новый слот действительно работает.</p>

<h2>Добавление и смена парольной фразы</h2>
<pre><code># Добавить новую фразу в свободный слот
sudo cryptsetup luksAddKey /dev/sda2

# Изменить существующую фразу
sudo cryptsetup luksChangeKey /dev/sda2

# Удалить конкретную фразу (будет запрошена удаляемая фраза)
sudo cryptsetup luksRemoveKey /dev/sda2
</code></pre>
<p>Не удаляйте последний рабочий слот. Если нужно убрать старую фразу, сначала добавьте новую, проверьте её, затем удалите старую.</p>

<h2>Создание ключевого файла</h2>
<p>Ключевой файл подходит для автоматического открытия второго диска после входа в систему или при загрузке. Сам файл надо хранить на защищённом разделе.</p>
<pre><code># Создать файл со случайным содержимым
sudo mkdir -p /etc/cryptsetup-keys.d
sudo dd if=/dev/urandom of=/etc/cryptsetup-keys.d/data.key bs=4096 count=1
sudo chmod 400 /etc/cryptsetup-keys.d/data.key

# Добавить keyfile в слот LUKS
sudo cryptsetup luksAddKey /dev/sda2 /etc/cryptsetup-keys.d/data.key
</code></pre>
<p>Имя <code>/etc/cryptsetup-keys.d/&lt;имя&gt;.key</code> удобно тем, что <code>systemd</code> может использовать его автоматически для контейнера с тем же именем.</p>

<h2>Автоматическое открытие через <code>crypttab</code></h2>
<p>Для не корневого раздела можно указать ключевой файл прямо в <code>/etc/crypttab</code>.</p>
<pre><code># Узнать UUID
sudo blkid /dev/sda2
</code></pre>
<pre><code># /etc/crypttab
data  UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  /etc/cryptsetup-keys.d/data.key  luks
</code></pre>
<pre><code># /etc/fstab
/dev/mapper/data  /mnt/data  ext4  defaults,noatime  0  2
</code></pre>
<p>Проверьте настройку без перезагрузки:</p>
<pre><code>sudo systemctl daemon-reload
sudo systemctl restart systemd-cryptsetup@data.service
sudo systemctl status systemd-cryptsetup@data.service
</code></pre>

<h2>Автоматическая разблокировка с <code>systemd-cryptenroll</code></h2>
<p>Для современных сценариев можно привязывать разблокировку к <code>TPM2</code> или токену <code>FIDO2</code>. Команда <code>systemd-cryptenroll</code> записывает такой метод в слот <code>LUKS2</code>.</p>
<pre><code># Посмотреть доступные варианты
systemd-cryptenroll --help

# Пример: зарегистрировать TPM2 (детали зависят от системы)
sudo systemd-cryptenroll --tpm2-device=auto /dev/sda2
</code></pre>
<p>Для <code>TPM2</code> есть нюансы с политикой <code>PCR</code> и обновлениями прошивки. Поэтому после настройки держите запасную парольную фразу в отдельном слоте.</p>

<h2>Удаление слота</h2>
<pre><code># Удалить слот по номеру
sudo cryptsetup luksKillSlot /dev/sda2 1

# Проверить оставшиеся слоты
sudo cryptsetup luksDump /dev/sda2
</code></pre>
<p>Удаляйте слот только после проверки другого способа входа. Если раздел нужен для загрузки, также проверьте, что <code>initramfs</code> и записи в <code>crypttab</code> соответствуют текущей схеме.</p>

<h2>Практический порядок</h2>
<ul>
  <li>сначала сделать резервную копию заголовка <code>LUKS</code>;</li>
  <li>добавить новый ключ или пароль;</li>
  <li>проверить открытие новым способом;</li>
  <li>только потом удалять старый слот;</li>
  <li>хранить запасной способ доступа отдельно от основного.</li>
</ul>
<p>Такое управление слотами делает шифрование удобнее: можно менять пароль без пересоздания раздела и аккуратно настраивать автоматическое открытие там, где это оправдано.</p>
