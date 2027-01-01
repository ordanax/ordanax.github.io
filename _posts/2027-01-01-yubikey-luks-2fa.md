---
layout: post
title: "YubiKey и LUKS: вход по токену вместо пароля"
description: "Как привязать YubiKey к зашифрованному диску LUKS2 через FIDO2 и systemd-cryptenroll, настроить загрузку и сохранить запасной доступ."
date: 2027-01-01 00:10:00 +0300
permalink: /yubikey-luks-2fa
categories:
  - linux
  - arch linux
  - security
tags:
  - luks
  - yubikey
  - fido2
  - security
---
<p>Привязать <code>YubiKey</code> к диску <code>LUKS2</code> проще всего через стандарт <code>FIDO2</code> и штатную утилиту <code>systemd-cryptenroll</code>: токен подтверждает разблокировку касанием, а парольная фраза остаётся запасным ключом. Способ работает без сторонних скриптов, но требует контейнер второй версии и поддержки <code>FIDO2</code> в <code>cryptsetup</code>.</p>

<h2>Проверить диск и подготовить пакеты</h2>
<p>Сначала убедитесь, что раздел использует именно <code>LUKS2</code>, а не первую версию формата. В <code>LUKS1</code> привязка через <code>FIDO2</code> недоступна.</p>
<pre><code>sudo cryptsetup luksDump /dev/nvme0n1p2 | head -n 5
sudo pacman -S libfido2 yubikey-manager
</code></pre>
<p>В выводе <code>luksDump</code> первая строка должна содержать <code>Version: 2</code>. Подключите токен и проверьте, что система его видит:</p>
<pre><code>ykman info
systemd-cryptenroll --fido2-device=list
</code></pre>

<h2>Записать ключ в свободный слот</h2>
<p>Перед любыми правками слотов сделайте резервную копию заголовка. Если существующий пароль случайно перезапишется, без копии вы потеряете доступ к файлам.</p>
<pre><code>sudo cryptsetup luksHeaderBackup /dev/nvme0n1p2 \
  --header-backup-file /root/luks-before-yubikey.img

sudo systemd-cryptenroll --fido2-device=/dev/hidraw0 /dev/nvme0n1p2
</code></pre>
<p>Утилита попросит текущую парольную фразу диска, затем предложит коснуться сенсора на ключе. Если нужен дополнительный запрос кода <code>PIN</code> от самого токена, добавьте флаг <code>--fido2-with-client-pin=yes</code>. Имя устройства <code>/dev/hidraw0</code> подставьте то, которое показала команда списка.</p>

<h2>Настроить разблокировку при загрузке</h2>
<p>На системах с хуком <code>sd-encrypt</code> инициализация образа уже умеет работать с токенами <code>FIDO2</code>. Проверьте файл <code>/etc/crypttab.initramfs</code> и аргументы ядра, затем пересоберите образ:</p>
<pre><code>sudo mkinitcpio -P
sudo cryptsetup luksDump /dev/nvme0n1p2 | grep -A 3 fido2
</code></pre>
<p>Перезагрузитесь и проверьте вход с ключом, не вынимая его из порта. Если разблокировка по токену не сработала, загрузочный экран всё равно предложит ввести обычную парольную фразу.</p>

<h2>Почему нельзя удалять пароль сразу</h2>
<p>Токен легко потерять, сломать или забыть в другом компьютере. Держите в <code>LUKS</code> минимум два независимых способа входа: сам <code>YubiKey</code> и длинную парольную фразу в надёжном месте. Для семьи или сервера полезно завести второй ключ-резерв в другом слоте.</p>

<h2>Как отвязать потерянный токен</h2>
<p>Если ключ потерян, удалите его слот из заголовка, пока устройство недоступно злоумышленнику. Посмотрите номера слотов через <code>luksDump</code> и очистите нужный:</p>
<pre><code>sudo systemd-cryptenroll --wipe-slot=fido2 /dev/nvme0n1p2
</code></pre>
<p>После очистки обновите резервную копию заголовка, чтобы в ней не осталась старая привязка.</p>
