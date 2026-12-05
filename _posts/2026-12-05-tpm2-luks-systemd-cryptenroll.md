---
layout: post
title: "TPM 2.0 и LUKS: разблокировка через systemd-cryptenroll"
description: "Как привязать LUKS2 к TPM 2.0 с помощью systemd-cryptenroll: выбор PCR, настройка initramfs и запасной пароль."
date: 2026-12-05 03:10:00 +0300
permalink: /tpm2-luks-systemd-cryptenroll
categories:
  - linux
  - arch linux
  - security
tags:
  - luks
  - tpm
  - systemd
  - arch-linux
---
<p><code>TPM 2.0</code> позволяет автоматически разблокировать зашифрованный раздел, если состояние загрузки совпадает с ожидаемым. В <code>Linux</code> это удобно настраивать через <code>systemd-cryptenroll</code>: в слот <code>LUKS2</code> записывается политика, а парольная фраза остаётся запасным способом входа.</p>

<h2>Проверка <code>TPM</code></h2>
<pre><code># Проверить наличие устройства TPM
ls /dev/tpm* 2>/dev/null
systemd-cryptenroll --tpm2-device=list

# Проверить, что раздел действительно LUKS2
sudo cryptsetup luksDump /dev/nvme0n1p2 | head -n 20
</code></pre>
<p>Если <code>TPM</code> нет или он отключён в настройках прошивки, <code>systemd-cryptenroll</code> не сможет его использовать. Перед экспериментами убедитесь, что у вас есть рабочая резервная парольная фраза.</p>

<h2>Выбор <code>PCR</code></h2>
<p><code>PCR</code> это регистры, в которые записываются измерения этапов загрузки. Чем больше регистров привязано, тем строже проверка, но тем выше шанс, что после обновления прошивки или загрузчика автоматическая разблокировка перестанет работать.</p>
<ul>
  <li>минимальная связка даёт меньше сюрпризов при обновлениях;</li>
  <li>строгая связка лучше защищает от подмены загрузки;</li>
  <li>после изменения политики нужен запасной пароль.</li>
</ul>
<p>Конкретный набор <code>PCR</code> зависит от вашей схемы загрузки. В документации <code>systemd-cryptenroll</code> и дистрибутива обычно советуют начать с консервативного набора и проверять поведение после обновлений.</p>

<h2>Привязка <code>TPM2</code></h2>
<pre><code># Пример с PIN и выбором PCR
sudo systemd-cryptenroll --tpm2-device=auto --tpm2-with-pin=yes --tpm2-pcrs=0+7 /dev/nvme0n1p2

# Проверить слоты
sudo systemd-cryptenroll /dev/nvme0n1p2
</code></pre>
<p>Параметр <code>--tpm2-with-pin=yes</code> добавляет запрос <code>PIN</code>. Это удобный компромисс: автоматическая проверка состояния системы дополняется коротким секретом.</p>

<h2>Настройка <code>crypttab</code></h2>
<p>Для загрузки с <code>systemd</code> в <code>initramfs</code> используется хук <code>sd-encrypt</code>. В <code>/etc/crypttab</code> можно указать использование <code>TPM2</code>.</p>
<pre><code># /etc/crypttab
cryptroot  UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  -  tpm2-device=auto
</code></pre>
<p>Если вы используете <code>PIN</code>, система запросит его при разблокировке. Точное поведение зависит от версии <code>systemd</code> и параметров записи слота.</p>

<h2>Настройка <code>mkinitcpio</code></h2>
<p>В <code>Arch Linux</code> для схемы с <code>systemd</code> хуки должны быть в правильном порядке.</p>
<pre><code># /etc/mkinitcpio.conf
HOOKS=(base systemd autodetect microcode modconf kms keyboard sd-vconsole block sd-encrypt filesystems fsck)
</code></pre>
<pre><code># Пересобрать initramfs
sudo mkinitcpio -P
</code></pre>
<p>Если раньше использовался хук <code>encrypt</code>, не смешивайте его с <code>sd-encrypt</code> без понимания различий. Это разные подходы к параметрам <code>crypttab</code> и командной строки загрузчика.</p>

<h2>Параметры загрузчика</h2>
<p>Для <code>sd-encrypt</code> обычно достаточно корректного <code>/etc/crypttab</code> внутри <code>initramfs</code> и параметра <code>root=</code>. Проверьте запись загрузчика и при необходимости обновите её.</p>
<pre><code>sudo bootctl list
sudo bootctl update
</code></pre>

<h2>Проверка и откат</h2>
<p>Перед перезагрузкой убедитесь, что парольная фраза всё ещё работает.</p>
<pre><code>sudo cryptsetup open --test-passphrase -v /dev/nvme0n1p2
sudo systemd-cryptenroll /dev/nvme0n1p2
</code></pre>
<p>Если после обновления прошивки или загрузчика автоматическая разблокировка перестала срабатывать, войдите по парольной фразе и заново запишите слот <code>TPM2</code>:</p>
<pre><code>sudo systemd-cryptenroll --wipe-slot=tpm2 /dev/nvme0n1p2
sudo systemd-cryptenroll --tpm2-device=auto --tpm2-pcrs=0+7 /dev/nvme0n1p2
</code></pre>

<h2>Итог</h2>
<p>Связка <code>TPM2</code> и <code>LUKS2</code> экономит время при загрузке, но не должна быть единственным ключом. Настраивайте её через <code>systemd-cryptenroll</code>, выбирайте понятную политику <code>PCR</code> и всегда оставляйте рабочую парольную фразу для восстановления.</p>
