---
layout: post
title: "Шифрование swap в Linux и проблема с гибернацией"
description: "Как зашифровать раздел подкачки через LUKS или случайный ключ, и почему гибернация требует отдельной настройки."
date: 2026-12-05 03:00:00 +0300
permalink: /shifrovanie-swap-luks-gibernaciya
categories:
  - linux
  - arch linux
  - security
tags:
  - luks
  - swap
  - encryption
  - arch-linux
---
<p>Раздел подкачки может содержать фрагменты памяти: пароли, ключи, куски открытых документов. Если основной диск зашифрован, а <code>swap</code> оставлен открытым, это слабое место. Есть два типовых варианта: шифровать <code>swap</code> случайным ключом при каждой загрузке или использовать постоянный контейнер <code>LUKS</code>.</p>

<h2>Когда достаточно случайного ключа</h2>
<p>Если гибернация не нужна, самый простой вариант это шифрование <code>swap</code> одноразовым ключом. После перезагрузки старое содержимое прочитать нельзя, потому что ключ не сохраняется.</p>
<pre><code># /etc/crypttab
cryptswap  /dev/sdXN  /dev/urandom  swap,cipher=aes-xts-plain64,size=256
</code></pre>
<pre><code># /etc/fstab
/dev/mapper/cryptswap  none  swap  defaults  0  0
</code></pre>
<p>Имя устройства лучше указывать стабильно. Для <code>GPT</code> удобно использовать путь <code>/dev/disk/by-partuuid/...</code>, чтобы не зависеть от порядка <code>sdX</code>.</p>

<h2>Постоянный <code>LUKS</code> для <code>swap</code></h2>
<p>Если <code>swap</code> нужен как обычный раздел с предсказуемой схемой, можно создать обычный <code>LUKS2</code> контейнер и форматировать его как подкачку.</p>
<pre><code>sudo cryptsetup luksFormat --type luks2 /dev/sdXN
sudo cryptsetup open /dev/sdXN cryptswap
sudo mkswap /dev/mapper/cryptswap
sudo swapon /dev/mapper/cryptswap
</code></pre>
<pre><code># /etc/crypttab
cryptswap  UUID=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx  none  luks
</code></pre>
<pre><code># /etc/fstab
/dev/mapper/cryptswap  none  swap  defaults  0  0
</code></pre>
<p>Этот вариант проще совмещать с ручной разблокировкой и общими правилами обслуживания <code>LUKS</code>.</p>

<h2>Почему гибернация усложняет схему</h2>
<p>При гибернации содержимое памяти записывается на <code>swap</code>, а потом читается при следующей загрузке. Значит ключ не может быть случайным: система должна открыть тот же раздел и восстановить образ памяти.</p>
<p>Для гибернации обычно нужно:</p>
<ul>
  <li>постоянный зашифрованный <code>swap</code> или <code>swapfile</code> на зашифрованном томе;</li>
  <li>настроенный <code>resume</code> в параметрах загрузки;</li>
  <li>хук <code>resume</code> в <code>initramfs</code> (для классической схемы <code>mkinitcpio</code>);</li>
  <li>достаточный размер подкачки под объём используемой памяти.</li>
</ul>

<h2>Пример для <code>mkinitcpio</code></h2>
<p>При использовании <code>LUKS</code> на корне и отдельного зашифрованного <code>swap</code> порядок хуков имеет значение.</p>
<pre><code># /etc/mkinitcpio.conf
HOOKS=(base udev autodetect keyboard keymap consolefont modconf block encrypt filesystems resume fsck)
</code></pre>
<pre><code># Параметр загрузчика (пример)
cryptdevice=UUID=&lt;uuid-luks&gt;:cryptroot root=/dev/mapper/cryptroot resume=/dev/mapper/cryptswap
</code></pre>
<p>После изменения конфигурации пересоберите образ:</p>
<pre><code>sudo mkinitcpio -P
</code></pre>

<h2>Проверка</h2>
<pre><code>swapon --show
lsblk -f
cat /proc/swaps
</code></pre>
<p>Если гибернация не работает, проверьте размер <code>swap</code>, наличие параметра <code>resume</code> и логи загрузки:</p>
<pre><code>journalctl -b | grep -i resume
</code></pre>

<h2>Что выбрать</h2>
<ul>
  <li>нет гибернации: <code>swap</code> на случайном ключе через <code>/dev/urandom</code>;</li>
  <li>нужна гибернация: постоянный <code>LUKS</code> и корректный <code>resume</code>;</li>
  <li>ноутбук с шифрованием диска: не оставляйте <code>swap</code> незашифрованным.</li>
</ul>
<p>Выбор зависит от режима работы. Для обычного сна со сбросом памяти в <code>RAM</code> случайный ключ проще и безопаснее по настройке. Для гибернации понадобится согласованная связка <code>LUKS</code>, <code>initramfs</code> и загрузчика.</p>
