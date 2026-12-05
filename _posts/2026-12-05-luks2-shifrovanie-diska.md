---
layout: post
title: "LUKS2: полное руководство по шифрованию диска"
description: "Как зашифровать раздел с помощью LUKS2: создание контейнера, открытие, форматирование, монтирование и резервная копия заголовка."
date: 2026-12-05 02:30:00 +0300
permalink: /luks2-shifrovanie-diska
categories:
  - linux
  - arch linux
  - security
tags:
  - luks
  - encryption
  - arch-linux
  - security
---
<p><code>LUKS2</code> это стандарт шифрования блочных устройств в <code>Linux</code>. Он хранит метаданные и слоты ключей в заголовке, поэтому один раздел можно открывать разными паролями или ключевыми файлами. Ниже базовый сценарий: подготовить раздел, создать контейнер, открыть его, создать файловую систему и настроить монтирование.</p>

<h2>Подготовка</h2>
<p>Перед шифрованием раздел должен быть пустым или вы должны иметь резервную копию. Форматирование в <code>LUKS</code> уничтожает текущую структуру данных на разделе.</p>
<pre><code># Посмотреть диски и разделы
lsblk -f
sudo blkid

# Пример: раздел /dev/sdb1 будет зашифрован
# Убедитесь, что он не смонтирован
sudo umount /dev/sdb1 2>/dev/null || true
</code></pre>

<h2>Создание контейнера <code>LUKS2</code></h2>
<p>Команда <code>cryptsetup</code> создаёт заголовок <code>LUKS2</code> и запрашивает парольную фразу. Для надёжности выбирайте длинную фразу, которую можно ввести без ошибок.</p>
<pre><code># Создать контейнер LUKS2
sudo cryptsetup luksFormat --type luks2 /dev/sdb1

# Проверить заголовок
sudo cryptsetup luksDump /dev/sdb1
</code></pre>
<p>В выводе <code>luksDump</code> видно версию, используемый шифр, параметры <code>argon2</code> и занятые слоты ключей.</p>

<h2>Открытие и форматирование</h2>
<p>После открытия контейнер появляется в <code>/dev/mapper/</code>. Работать с ним можно как с обычным блочным устройством.</p>
<pre><code># Открыть контейнер (имя vault можно выбрать любое)
sudo cryptsetup open /dev/sdb1 vault

# Проверить, что устройство появилось
ls -l /dev/mapper/vault

# Создать файловую систему
sudo mkfs.ext4 -L vault /dev/mapper/vault
</code></pre>
<p>Если нужна другая файловая система, вместо <code>mkfs.ext4</code> используйте подходящую утилиту, например <code>mkfs.btrfs</code> или <code>mkfs.xfs</code>.</p>

<h2>Монтирование</h2>
<pre><code># Смонтировать
sudo mkdir -p /mnt/vault
sudo mount /dev/mapper/vault /mnt/vault

# Проверить
df -h /mnt/vault
</code></pre>
<p>Для ручного отключения сначала размонтируйте файловую систему, затем закройте контейнер:</p>
<pre><code>sudo umount /mnt/vault
sudo cryptsetup close vault
</code></pre>

<h2>Подключение через <code>crypttab</code> и <code>fstab</code></h2>
<p>Если раздел должен открываться при загрузке, добавьте его в <code>/etc/crypttab</code>, а файловую систему в <code>/etc/fstab</code>. Удобно ссылаться на <code>UUID</code> контейнера <code>LUKS</code>.</p>
<pre><code># Узнать UUID раздела LUKS
sudo blkid /dev/sdb1
</code></pre>
<pre><code># /etc/crypttab
vault UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx none luks
</code></pre>
<pre><code># /etc/fstab
/dev/mapper/vault  /mnt/vault  ext4  defaults,noatime  0  2
</code></pre>
<p>После правки проверьте конфигурацию перезагрузкой в удобный момент. Ошибка в этих файлах может остановить загрузку.</p>

<h2>Резервная копия заголовка</h2>
<p>Заголовок <code>LUKS2</code> нужен для расшифровки. Его повреждение делает раздел недоступным даже при правильном пароле.</p>
<pre><code># Сохранить заголовок
sudo cryptsetup luksHeaderBackup /dev/sdb1 \
  --header-backup-file /root/luks-sdb1-header.img

# Ограничить доступ к файлу
sudo chmod 600 /root/luks-sdb1-header.img
</code></pre>
<p>Храните копию отдельно от зашифрованного диска. Если копия лежит рядом с самим диском, при потере носителя она тоже пропадёт.</p>

<h2>Полезные проверки</h2>
<pre><code># Проверить парольную фразу без открытия сессии
sudo cryptsetup open --test-passphrase -v /dev/sdb1

# Посмотреть состояние открытого устройства
sudo cryptsetup status vault
</code></pre>
<p><code>LUKS2</code> подходит для внешних дисков, разделов с файлами и системных установок. Для рабочей схемы достаточно помнить три вещи: длинная парольная фраза, резервная копия заголовка и проверка <code>crypttab</code>/<code>fstab</code> перед перезагрузкой.</p>
